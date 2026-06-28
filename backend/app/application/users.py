from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_tenant_scope_ids_for_filter,
)
from backend.app.domain.users import (
    UserGroupCreate,
    UserGroupMembershipCreate,
    UserGroupMembershipPublic,
    UserGroupPublic,
    UserPublic,
)
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import (
    user_from_row,
    user_group_from_row,
    user_group_membership_from_row,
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
                SELECT id, username, email, tenant_id, person_id, created_at
                FROM users
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def list_user_groups(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[UserGroupPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            user_group_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, created_at
                FROM user_groups
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_user_group(user_group: UserGroupCreate, *, current_user: UserPublic) -> UserGroupPublic:
    with get_session() as session:
        created_user_group_row = None
        try:
            created_user_group_row = fetch_one(
                session,
                """
                INSERT INTO user_groups (id, tenant_id, name)
                VALUES (%s, %s, %s)
                RETURNING id, tenant_id, name, created_at
                """,
                (generate_ulid(), current_user.tenant_id, user_group.name.strip()),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A user group with that name already exists.",
            )

        assert created_user_group_row is not None
        return user_group_from_row(created_user_group_row)


def list_user_group_memberships(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[UserGroupMembershipPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            user_group_membership_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, user_id, user_group_id, created_at
                FROM user_group_memberships
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_user_group_membership(
    user_group_membership: UserGroupMembershipCreate,
    *,
    current_user: UserPublic,
) -> UserGroupMembershipPublic:
    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="users",
            record_id=user_group_membership.user_id,
            tenant_id=current_user.tenant_id,
            missing_message="User does not exist.",
        )
        ensure_tenant_record_exists(
            session,
            table="user_groups",
            record_id=user_group_membership.user_group_id,
            tenant_id=current_user.tenant_id,
            missing_message="User group does not exist.",
        )

        created_user_group_membership_row = None
        try:
            created_user_group_membership_row = fetch_one(
                session,
                """
                INSERT INTO user_group_memberships (id, tenant_id, user_id, user_group_id)
                VALUES (%s, %s, %s, %s)
                RETURNING id, tenant_id, user_id, user_group_id, created_at
                """,
                (
                    generate_ulid(),
                    current_user.tenant_id,
                    user_group_membership.user_id,
                    user_group_membership.user_group_id,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="This user is already a member of that group.",
                foreign_key_message="User or user group does not exist.",
            )

        assert created_user_group_membership_row is not None
        return user_group_membership_from_row(created_user_group_membership_row)
