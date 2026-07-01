from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.auth.use_cases import password_hash
from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    ensure_tenant_default_groups,
    ensure_tenant_record_exists,
    ensure_user_membership,
    normalize_email,
    raise_integrity_http_error,
    resolve_tenant_write_id_for_filter,
    resolve_tenant_scope_ids_for_filter,
)
from backend.app.domain.users import (
    UserCreate,
    GroupCreate,
    GroupMembershipCreate,
    GroupMembershipPublic,
    GroupPublic,
    GroupUpdate,
    UserPublic,
    UserUpdate,
)
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import (
    group_from_row,
    user_from_row,
)


def _ensure_user_in_tenant_scope(
    session,
    *,
    user_id: str,
    tenant_scope_ids: list[str],
) -> None:
    user_membership = fetch_one(
        session,
        """
        SELECT EXISTS(
            SELECT 1
            FROM user_group_memberships
            WHERE user_id = %s
              AND tenant_id = ANY(%s)
        ) AS has_membership
        """,
        (user_id, tenant_scope_ids),
    )
    if not user_membership or not user_membership["has_membership"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )


def list_users(*, tenant_filter: str | None, current_user: UserPublic) -> list[UserPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            user_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT DISTINCT u.id, u.username, u.email, u.person_id, u.deactivated_at, u.created_at
                FROM users u
                JOIN user_group_memberships m
                  ON m.user_id = u.id
                WHERE m.tenant_id = ANY(%s)
                ORDER BY u.created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_user(
    user: UserCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> UserPublic:
    email = normalize_email(user.email)
    username = user.username.strip()

    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=user.person_id,
            tenant_id=tenant_id,
            missing_message="Person does not exist.",
        )

        created_user_row = None
        try:
            created_user_row = fetch_one(
                session,
                """
                INSERT INTO users (id, username, email, password_hash, person_id)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, username, email, person_id, deactivated_at, created_at
                """,
                (
                    generate_ulid(),
                    username,
                    email,
                    password_hash.hash(user.password),
                    user.person_id,
                ),
            )
            _, tenant_users_group_id = ensure_tenant_default_groups(session, tenant_id)
            ensure_user_membership(
                session,
                tenant_id=tenant_id,
                user_id=str(created_user_row["id"]),
                user_group_id=tenant_users_group_id,
            )
            execute_sql(
                session,
                """
                INSERT INTO user_preferences (user_id, default_tenant_id)
                VALUES (%s, %s)
                ON CONFLICT (user_id) DO NOTHING
                """,
                (created_user_row["id"], tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A user with that username or email already exists.",
                foreign_key_message="User references a record that does not exist.",
            )

        assert created_user_row is not None
        return user_from_row(created_user_row)


def read_user(
    user_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> UserPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            """
            SELECT id, username, email, person_id, deactivated_at, created_at
            FROM users
            WHERE id = %s
            """,
            (user_id,),
        )
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        _ensure_user_in_tenant_scope(
            session,
            user_id=user_id,
            tenant_scope_ids=tenant_scope_ids,
        )

        return user_from_row(row)


def update_user(
    user_id: str,
    user: UserUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> UserPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        existing_user_row = fetch_one(
            session,
            """
            SELECT id, username, email, person_id, deactivated_at
            FROM users
            WHERE id = %s
            """,
            (user_id,),
        )
        if not existing_user_row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        _ensure_user_in_tenant_scope(session, user_id=user_id, tenant_scope_ids=[tenant_id])

        username = (
            user.username.strip()
            if user.username is not None
            else existing_user_row["username"]
        )
        email = (
            normalize_email(user.email)
            if user.email is not None
            else existing_user_row["email"]
        )
        password_hash_value = (
            password_hash.hash(user.password)
            if user.password is not None
            else None
        )
        provided_fields = getattr(user, "model_fields_set", getattr(user, "__fields_set__", set()))
        person_id = (
            user.person_id
            if "person_id" in provided_fields
            else existing_user_row["person_id"]
        )
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=person_id,
            tenant_id=tenant_id,
            missing_message="Person does not exist.",
        )

        updated_user_row = None
        try:
            updated_user_row = fetch_one(
                session,
                """
                UPDATE users
                SET username = %s,
                    email = %s,
                    password_hash = COALESCE(%s, password_hash),
                    person_id = %s,
                    updated_at = now()
                WHERE id = %s
                RETURNING id, username, email, person_id, deactivated_at, created_at
                """,
                (
                    username,
                    email,
                    password_hash_value,
                    person_id,
                    user_id,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A user with that username or email already exists.",
                foreign_key_message="User references a record that does not exist.",
            )

        assert updated_user_row is not None
        return user_from_row(updated_user_row)


def delete_user(
    user_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> None:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        row = fetch_one(
            session,
            """
            SELECT id
            FROM users
            WHERE id = %s
            """,
            (user_id,),
        )
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        _ensure_user_in_tenant_scope(session, user_id=user_id, tenant_scope_ids=[tenant_id])
        if user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot delete your own user.",
            )

        try:
            execute_sql(
                session,
                """
                DELETE FROM users
                WHERE id = %s
                """,
                (user_id,),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="User cannot be deleted while referenced by other records.",
            )


def deactivate_user(
    user_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> UserPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        row = fetch_one(
            session,
            """
            SELECT id
            FROM users
            WHERE id = %s
            """,
            (user_id,),
        )
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        _ensure_user_in_tenant_scope(session, user_id=user_id, tenant_scope_ids=[tenant_id])
        if user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot deactivate your own user.",
            )

        deactivated_user_row = fetch_one(
            session,
            """
            UPDATE users
            SET deactivated_at = COALESCE(deactivated_at, now()),
                updated_at = now()
            WHERE id = %s
            RETURNING id, username, email, person_id, deactivated_at, created_at
            """,
            (user_id,),
        )
        session.commit()

        assert deactivated_user_row is not None
        return user_from_row(deactivated_user_row)


def restore_user(
    user_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> UserPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        row = fetch_one(
            session,
            """
            SELECT id
            FROM users
            WHERE id = %s
            """,
            (user_id,),
        )
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        _ensure_user_in_tenant_scope(session, user_id=user_id, tenant_scope_ids=[tenant_id])

        restored_user_row = fetch_one(
            session,
            """
            UPDATE users
            SET deactivated_at = NULL,
                updated_at = now()
            WHERE id = %s
            RETURNING id, username, email, person_id, deactivated_at, created_at
            """,
            (user_id,),
        )
        session.commit()

        assert restored_user_row is not None
        return user_from_row(restored_user_row)


def list_groups_for_user(
    user_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[GroupPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        user_row = fetch_one(
            session,
            """
            SELECT id
            FROM users
            WHERE id = %s
            """,
            (user_id,),
        )
        if not user_row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        _ensure_user_in_tenant_scope(
            session,
            user_id=user_id,
            tenant_scope_ids=tenant_scope_ids,
        )

        return [
            group_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT g.id, g.tenant_id, g.project_id, g.name, g.archived_at, g.created_at
                FROM user_groups g
                JOIN user_group_memberships m
                  ON m.user_group_id = g.id
                 AND m.tenant_id = g.tenant_id
                WHERE m.user_id = %s
                  AND m.tenant_id = ANY(%s)
                ORDER BY g.name ASC
                """,
                (user_id, tenant_scope_ids),
            )
        ]


def list_groups(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[GroupPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            group_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, project_id, name, archived_at, created_at
                FROM user_groups
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_group(
    group: GroupCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> GroupPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        ensure_tenant_record_exists(
            session,
            table="projects",
            record_id=group.project_id,
            tenant_id=tenant_id,
            missing_message="Project does not exist.",
            include_root_shared=True,
        )

        created_group_row = None
        try:
            created_group_row = fetch_one(
                session,
                """
                INSERT INTO user_groups (id, tenant_id, project_id, name)
                VALUES (%s, %s, %s, %s)
                RETURNING id, tenant_id, project_id, name, archived_at, created_at
                """,
                (generate_ulid(), tenant_id, group.project_id, group.name.strip()),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A group with that name already exists.",
            )

        assert created_group_row is not None
        return group_from_row(created_group_row)


def read_group(
    group_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> GroupPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            """
            SELECT id, tenant_id, project_id, name, archived_at, created_at
            FROM user_groups
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (group_id, tenant_scope_ids),
        )
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found.",
            )

        return group_from_row(row)


def update_group(
    group_id: str,
    group: GroupUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> GroupPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        existing_group_row = fetch_one(
            session,
            """
            SELECT id, tenant_id, project_id, name
            FROM user_groups
            WHERE id = %s
            """,
            (group_id,),
        )
        if not existing_group_row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found.",
            )
        if str(existing_group_row["tenant_id"]) != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this group.",
            )

        name = (
            group.name.strip()
            if group.name is not None
            else existing_group_row["name"]
        )
        provided_fields = getattr(group, "model_fields_set", getattr(group, "__fields_set__", set()))
        project_id = group.project_id if "project_id" in provided_fields else existing_group_row["project_id"]
        ensure_tenant_record_exists(
            session,
            table="projects",
            record_id=project_id,
            tenant_id=tenant_id,
            missing_message="Project does not exist.",
            include_root_shared=True,
        )

        updated_group_row = None
        try:
            updated_group_row = fetch_one(
                session,
                """
                UPDATE user_groups
                SET project_id = %s, name = %s, updated_at = now()
                WHERE id = %s AND tenant_id = %s
                RETURNING id, tenant_id, project_id, name, archived_at, created_at
                """,
                (project_id, name, group_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A group with that name already exists.",
            )

        assert updated_group_row is not None
        return group_from_row(updated_group_row)


def delete_group(
    group_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> None:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        row = fetch_one(
            session,
            """
            SELECT id, tenant_id
            FROM user_groups
            WHERE id = %s
            """,
            (group_id,),
        )
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found.",
            )
        if str(row["tenant_id"]) != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this group.",
            )

        try:
            execute_sql(
                session,
                """
                DELETE FROM user_groups
                WHERE id = %s AND tenant_id = %s
                """,
                (group_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message=(
                    "Group cannot be deleted while referenced by other records."
                ),
            )


def archive_group(
    group_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> GroupPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        row = fetch_one(
            session,
            """
            SELECT id, tenant_id
            FROM user_groups
            WHERE id = %s
            """,
            (group_id,),
        )
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found.",
            )
        if str(row["tenant_id"]) != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this group.",
            )

        archived_group_row = fetch_one(
            session,
            """
            UPDATE user_groups
            SET archived_at = COALESCE(archived_at, now()),
                updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING id, tenant_id, project_id, name, archived_at, created_at
            """,
            (group_id, tenant_id),
        )
        session.commit()

        assert archived_group_row is not None
        return group_from_row(archived_group_row)


def restore_group(
    group_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> GroupPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        row = fetch_one(
            session,
            """
            SELECT id, tenant_id
            FROM user_groups
            WHERE id = %s
            """,
            (group_id,),
        )
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found.",
            )
        if str(row["tenant_id"]) != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this group.",
            )

        restored_group_row = fetch_one(
            session,
            """
            UPDATE user_groups
            SET archived_at = NULL,
                updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING id, tenant_id, project_id, name, archived_at, created_at
            """,
            (group_id, tenant_id),
        )
        session.commit()

        assert restored_group_row is not None
        return group_from_row(restored_group_row)


def add_membership_to_group(
    group_id: str,
    membership: GroupMembershipCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> GroupMembershipPublic:
    if bool(membership.user_id) == bool(membership.member_group_id):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Provide exactly one of user_id or member_group_id.",
        )

    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        ensure_tenant_record_exists(
            session,
            table="user_groups",
            record_id=group_id,
            tenant_id=tenant_id,
            missing_message="Group does not exist.",
        )

        if membership.user_id:
            user_row = fetch_one(
                session,
                """
                SELECT id
                FROM users
                WHERE id = %s
                """,
                (membership.user_id,),
            )
            if not user_row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User does not exist.",
                )
            membership_row = fetch_one(
                session,
                """
                INSERT INTO user_group_memberships (id, tenant_id, user_id, user_group_id)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (tenant_id, user_group_id, user_id) DO UPDATE
                SET updated_at = user_group_memberships.updated_at
                RETURNING id, tenant_id, user_id, created_at
                """,
                (generate_ulid(), tenant_id, membership.user_id, group_id),
            )
            session.commit()
            assert membership_row is not None
            return GroupMembershipPublic(
                id=str(membership_row["id"]),
                tenant_id=str(membership_row["tenant_id"]),
                member_type="user",
                user_id=str(membership_row["user_id"]),
                created_at=membership_row["created_at"],
            )

        assert membership.member_group_id is not None
        ensure_tenant_record_exists(
            session,
            table="user_groups",
            record_id=membership.member_group_id,
            tenant_id=tenant_id,
            missing_message="Nested group does not exist.",
        )
        if group_id == membership.member_group_id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="A group cannot contain itself.",
            )

        cycle_row = fetch_one(
            session,
            """
            WITH RECURSIVE descendants AS (
                SELECT member_group_id
                FROM user_group_group_memberships
                WHERE tenant_id = %s AND parent_group_id = %s
                UNION
                SELECT m.member_group_id
                FROM user_group_group_memberships m
                JOIN descendants d
                  ON d.member_group_id = m.parent_group_id
                WHERE m.tenant_id = %s
            )
            SELECT 1
            FROM descendants
            WHERE member_group_id = %s
            LIMIT 1
            """,
            (tenant_id, membership.member_group_id, tenant_id, group_id),
        )
        if cycle_row:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Nested group would create a cycle.",
            )

        try:
            membership_row = fetch_one(
                session,
                """
                INSERT INTO user_group_group_memberships (
                    id,
                    tenant_id,
                    parent_group_id,
                    member_group_id
                )
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (tenant_id, parent_group_id, member_group_id) DO UPDATE
                SET updated_at = user_group_group_memberships.updated_at
                RETURNING id, tenant_id, member_group_id, created_at
                """,
                (generate_ulid(), tenant_id, group_id, membership.member_group_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Group does not exist.",
                check_message="A group cannot contain itself.",
            )

        assert membership_row is not None
        return GroupMembershipPublic(
            id=str(membership_row["id"]),
            tenant_id=str(membership_row["tenant_id"]),
            member_type="group",
            member_group_id=str(membership_row["member_group_id"]),
            created_at=membership_row["created_at"],
        )


def remove_membership_from_group(
    group_id: str,
    membership_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> None:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        ensure_tenant_record_exists(
            session,
            table="user_groups",
            record_id=group_id,
            tenant_id=tenant_id,
            missing_message="Group does not exist.",
        )

        deleted_membership = fetch_one(
            session,
            """
            DELETE FROM user_group_memberships
            WHERE id = %s
              AND tenant_id = %s
              AND user_group_id = %s
            RETURNING id
            """,
            (membership_id, tenant_id, group_id),
        )
        if deleted_membership:
            session.commit()
            return

        deleted_membership = fetch_one(
            session,
            """
            DELETE FROM user_group_group_memberships
            WHERE id = %s
              AND tenant_id = %s
              AND parent_group_id = %s
            RETURNING id
            """,
            (membership_id, tenant_id, group_id),
        )
        if not deleted_membership:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group membership not found.",
            )
        session.commit()


def list_memberships_for_group(
    group_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[GroupMembershipPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        group_row = fetch_one(
            session,
            """
            SELECT id
            FROM user_groups
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (group_id, tenant_scope_ids),
        )
        if not group_row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found.",
            )

        user_member_rows = fetch_all(
            session,
            """
            SELECT id, tenant_id, user_id, created_at
            FROM user_group_memberships
            WHERE user_group_id = %s
              AND tenant_id = ANY(%s)
            """,
            (group_id, tenant_scope_ids),
        )
        group_member_rows = fetch_all(
            session,
            """
            SELECT id, tenant_id, member_group_id, created_at
            FROM user_group_group_memberships
            WHERE parent_group_id = %s
              AND tenant_id = ANY(%s)
            """,
            (group_id, tenant_scope_ids),
        )

        memberships = [
            GroupMembershipPublic(
                id=str(row["id"]),
                tenant_id=str(row["tenant_id"]),
                member_type="user",
                user_id=str(row["user_id"]),
                created_at=row["created_at"],
            )
            for row in user_member_rows
        ]
        memberships.extend(
            GroupMembershipPublic(
                id=str(row["id"]),
                tenant_id=str(row["tenant_id"]),
                member_type="group",
                member_group_id=str(row["member_group_id"]),
                created_at=row["created_at"],
            )
            for row in group_member_rows
        )

        return sorted(
            memberships,
            key=lambda membership: membership.created_at,
            reverse=True,
        )
