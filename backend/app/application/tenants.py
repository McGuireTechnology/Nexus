from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application import service as service_use_cases
from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    ensure_tenant_default_groups,
    ensure_user_membership,
    raise_integrity_http_error,
    resolve_accessible_tenant_ids,
    resolve_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.core.config import ROOT_TENANT_ID
from backend.app.domain.tenants import (
    CurrentProjectUpdate,
    CurrentTenantUpdate,
    TenantCreate,
    TenantPublic,
    TenantUpdate,
    UserPreferencePublic,
    UserPreferenceUpdate,
    UserSessionPublic,
)
from backend.app.domain.projects import ProjectPublic
from backend.app.domain.service import IssuePublic
from backend.app.domain.users import GroupPublic, UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import group_from_row, project_from_row, tenant_from_row
from backend.app.infrastructure.mappers.service import issue_from_row


TENANT_SELECT_COLUMNS = """
id, name, tenant_admin_group_id, tenant_users_group_id, archived_at, created_at
"""
PROJECT_SELECT_COLUMNS = "id, tenant_id, name, description, archived_at, created_at"


def _tenant_not_found() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Tenant not found.",
    )


def _project_not_found() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Project not found.",
    )


def _ensure_tenant_read_access(session, *, current_user: UserPublic, tenant_id: str) -> None:
    tenant_ids = resolve_accessible_tenant_ids(session, current_user)
    if tenant_id not in tenant_ids:
        raise _tenant_not_found()


def _tenant_row(session, tenant_id: str):
    return fetch_one(
        session,
        f"""
        SELECT {TENANT_SELECT_COLUMNS}
        FROM tenants
        WHERE id = %s
        """,
        (tenant_id,),
    )


def _current_project_row(session, *, current_user: UserPublic):
    current_project_id = getattr(current_user, "current_project_id", None)
    if current_project_id:
        row = fetch_one(
            session,
            f"""
            SELECT {PROJECT_SELECT_COLUMNS}
            FROM projects
            WHERE id = %s
              AND tenant_id = ANY(%s)
            """,
            (current_project_id, [current_user.current_tenant_id, ROOT_TENANT_ID]),
        )
        if row:
            return row

    return fetch_one(
        session,
        f"""
        SELECT {PROJECT_SELECT_COLUMNS}
        FROM projects
        WHERE tenant_id = ANY(%s)
          AND archived_at IS NULL
        ORDER BY tenant_id = %s DESC, name ASC
        LIMIT 1
        """,
        ([current_user.current_tenant_id, ROOT_TENANT_ID], current_user.current_tenant_id),
    )


def _ensure_project_read_access(session, *, current_user: UserPublic, project_id: str):
    row = fetch_one(
        session,
        f"""
        SELECT {PROJECT_SELECT_COLUMNS}
        FROM projects
        WHERE id = %s
          AND tenant_id = ANY(%s)
        """,
        (project_id, [current_user.current_tenant_id, ROOT_TENANT_ID]),
    )
    if not row:
        raise _project_not_found()
    return row


def list_tenants(*, tenant_filter: str | None, current_user: UserPublic) -> list[TenantPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            tenant_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {TENANT_SELECT_COLUMNS}
                FROM tenants
                WHERE id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_tenant(tenant: TenantCreate, *, current_user: UserPublic) -> TenantPublic:
    with get_session() as session:
        created_tenant_row = None
        try:
            created_tenant_row = fetch_one(
                session,
                """
                INSERT INTO tenants (id, name)
                VALUES (%s, %s)
                RETURNING id, name, created_at
                """,
                (generate_ulid(), tenant.name.strip()),
            )

            tenant_admin_group_id, tenant_users_group_id = ensure_tenant_default_groups(
                session,
                str(created_tenant_row["id"]),
            )

            execute_sql(
                session,
                """
                INSERT INTO user_preferences (user_id, default_tenant_id)
                VALUES (%s, %s)
                ON CONFLICT (user_id) DO UPDATE
                SET default_tenant_id = EXCLUDED.default_tenant_id,
                    updated_at = now()
                """,
                (current_user.id, created_tenant_row["id"]),
            )

            ensure_user_membership(
                session,
                tenant_id=str(created_tenant_row["id"]),
                user_id=current_user.id,
                user_group_id=tenant_admin_group_id,
            )
            ensure_user_membership(
                session,
                tenant_id=str(created_tenant_row["id"]),
                user_id=current_user.id,
                user_group_id=tenant_users_group_id,
            )

            created_tenant_row = _tenant_row(session, str(created_tenant_row["id"]))
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A tenant with that name already exists.",
            )

        assert created_tenant_row is not None
        return tenant_from_row(created_tenant_row)


def read_tenant(
    tenant_id: str,
    *,
    current_user: UserPublic,
) -> TenantPublic:
    with get_session() as session:
        _ensure_tenant_read_access(session, current_user=current_user, tenant_id=tenant_id)
        row = _tenant_row(session, tenant_id)
        if not row:
            raise _tenant_not_found()

        return tenant_from_row(row)


def update_tenant(
    tenant_id: str,
    tenant: TenantUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> TenantPublic:
    with get_session() as session:
        tenant_write_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_write_id)

        row = _tenant_row(session, tenant_id)
        if not row:
            raise _tenant_not_found()
        if tenant_write_id != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this tenant.",
            )
        if tenant.name is None:
            return tenant_from_row(row)

        updated_tenant_row = None
        try:
            updated_tenant_row = fetch_one(
                session,
                f"""
                UPDATE tenants
                SET name = %s, updated_at = now()
                WHERE id = %s
                RETURNING {TENANT_SELECT_COLUMNS}
                """,
                (tenant.name.strip(), tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A tenant with that name already exists.",
            )

        assert updated_tenant_row is not None
        return tenant_from_row(updated_tenant_row)


def delete_tenant(
    tenant_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> None:
    with get_session() as session:
        tenant_write_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_write_id)

        row = _tenant_row(session, tenant_id)
        if not row:
            raise _tenant_not_found()
        if tenant_write_id != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this tenant.",
            )
        if tenant_id == ROOT_TENANT_ID:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Shared tenant cannot be deleted.",
            )
        if current_user.current_tenant_id == tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Switch to another tenant before deleting this tenant.",
            )

        try:
            execute_sql(
                session,
                """
                DELETE FROM tenants
                WHERE id = %s
                """,
                (tenant_id,),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Tenant cannot be deleted while referenced by other records.",
            )


def archive_tenant(
    tenant_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> TenantPublic:
    with get_session() as session:
        tenant_write_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_write_id)

        row = _tenant_row(session, tenant_id)
        if not row:
            raise _tenant_not_found()
        if tenant_write_id != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this tenant.",
            )
        if tenant_id == ROOT_TENANT_ID:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Shared tenant cannot be archived.",
            )
        if current_user.current_tenant_id == tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Switch to another tenant before archiving this tenant.",
            )

        archived_tenant_row = fetch_one(
            session,
            f"""
            UPDATE tenants
            SET archived_at = COALESCE(archived_at, now()),
                updated_at = now()
            WHERE id = %s
            RETURNING {TENANT_SELECT_COLUMNS}
            """,
            (tenant_id,),
        )
        session.commit()

        assert archived_tenant_row is not None
        return tenant_from_row(archived_tenant_row)


def restore_tenant(
    tenant_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> TenantPublic:
    with get_session() as session:
        tenant_write_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_write_id)

        row = _tenant_row(session, tenant_id)
        if not row:
            raise _tenant_not_found()
        if tenant_write_id != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this tenant.",
            )

        restored_tenant_row = fetch_one(
            session,
            f"""
            UPDATE tenants
            SET archived_at = NULL,
                updated_at = now()
            WHERE id = %s
            RETURNING {TENANT_SELECT_COLUMNS}
            """,
            (tenant_id,),
        )
        session.commit()

        assert restored_tenant_row is not None
        return tenant_from_row(restored_tenant_row)


def list_tenant_groups(tenant_id: str, *, current_user: UserPublic) -> list[GroupPublic]:
    with get_session() as session:
        _ensure_tenant_read_access(session, current_user=current_user, tenant_id=tenant_id)
        return [
            group_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, project_id, name, archived_at, created_at
                FROM user_groups
                WHERE tenant_id = %s
                ORDER BY name ASC
                """,
                (tenant_id,),
            )
        ]


def list_current_user_tenants(*, current_user: UserPublic) -> list[TenantPublic]:
    with get_session() as session:
        tenant_ids = resolve_accessible_tenant_ids(session, current_user)
        return [
            tenant_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {TENANT_SELECT_COLUMNS}
                FROM tenants
                WHERE id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_ids,),
            )
        ]


def read_current_tenant(*, current_user: UserPublic) -> TenantPublic:
    with get_session() as session:
        row = _tenant_row(session, current_user.current_tenant_id)
        if not row:
            raise _tenant_not_found()

        return tenant_from_row(row)


def set_current_tenant(
    selection: CurrentTenantUpdate,
    *,
    current_user: UserPublic,
    token_jti: str,
    expires_at: datetime,
) -> TenantPublic:
    with get_session() as session:
        _ensure_tenant_read_access(
            session,
            current_user=current_user,
            tenant_id=selection.tenant_id,
        )
        row = _tenant_row(session, selection.tenant_id)
        if not row:
            raise _tenant_not_found()
        if row["archived_at"]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Archived tenant cannot be selected.",
            )

        execute_sql(
            session,
            """
            INSERT INTO user_preferences (user_id, default_tenant_id)
            VALUES (%s, %s)
            ON CONFLICT (user_id) DO UPDATE
            SET default_tenant_id = EXCLUDED.default_tenant_id,
                default_project_id = NULL,
                updated_at = now()
            """,
            (current_user.id, selection.tenant_id),
        )
        execute_sql(
            session,
            """
            INSERT INTO user_sessions (id, user_id, token_jti, current_tenant_id, current_project_id, expires_at)
            VALUES (%s, %s, %s, %s, NULL, %s)
            ON CONFLICT (token_jti) DO UPDATE
            SET current_tenant_id = EXCLUDED.current_tenant_id,
                current_project_id = NULL,
                expires_at = EXCLUDED.expires_at,
                updated_at = now()
            """,
            (generate_ulid(), current_user.id, token_jti, selection.tenant_id, expires_at),
        )
        session.commit()

        return tenant_from_row(row)


def list_current_user_groups(*, current_user: UserPublic) -> list[GroupPublic]:
    with get_session() as session:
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
                  AND m.tenant_id = %s
                ORDER BY g.name ASC
                """,
                (current_user.id, current_user.current_tenant_id),
            )
        ]


def list_current_user_projects(*, current_user: UserPublic) -> list[ProjectPublic]:
    with get_session() as session:
        return [
            project_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {PROJECT_SELECT_COLUMNS}
                FROM projects
                WHERE tenant_id = ANY(%s)
                ORDER BY tenant_id = %s DESC, name ASC
                """,
                ([current_user.current_tenant_id, ROOT_TENANT_ID], current_user.current_tenant_id),
            )
        ]


def read_current_project(*, current_user: UserPublic) -> ProjectPublic:
    with get_session() as session:
        row = _current_project_row(session, current_user=current_user)
        if not row:
            raise _project_not_found()

        return project_from_row(row)


def set_current_project(
    selection: CurrentProjectUpdate,
    *,
    current_user: UserPublic,
    token_jti: str,
    expires_at: datetime,
) -> ProjectPublic:
    with get_session() as session:
        row = _ensure_project_read_access(
            session,
            current_user=current_user,
            project_id=selection.project_id,
        )
        if row["archived_at"]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Archived project cannot be selected.",
            )

        execute_sql(
            session,
            """
            INSERT INTO user_preferences (user_id, default_tenant_id, default_project_id)
            VALUES (%s, %s, %s)
            ON CONFLICT (user_id) DO UPDATE
            SET default_project_id = EXCLUDED.default_project_id,
                updated_at = now()
            """,
            (current_user.id, current_user.current_tenant_id, selection.project_id),
        )
        execute_sql(
            session,
            """
            INSERT INTO user_sessions (id, user_id, token_jti, current_tenant_id, current_project_id, expires_at)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (token_jti) DO UPDATE
            SET current_project_id = EXCLUDED.current_project_id,
                expires_at = EXCLUDED.expires_at,
                updated_at = now()
            """,
            (
                generate_ulid(),
                current_user.id,
                token_jti,
                current_user.current_tenant_id,
                selection.project_id,
                expires_at,
            ),
        )
        session.commit()

        return project_from_row(row)


def list_current_project_issues(*, current_user: UserPublic) -> list[IssuePublic]:
    with get_session() as session:
        project_row = _current_project_row(session, current_user=current_user)
        if not project_row:
            raise _project_not_found()

        return [
            issue_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {service_use_cases.ISSUE_SELECT_COLUMNS}
                FROM issues
                WHERE project_id = %s
                  AND tenant_id = ANY(%s)
                ORDER BY opened_at DESC, created_at DESC
                """,
                (
                    project_row["id"],
                    [current_user.current_tenant_id, ROOT_TENANT_ID],
                ),
            )
        ]


def list_current_user_sessions(
    *,
    current_user: UserPublic,
    token_jti: str,
) -> list[UserSessionPublic]:
    with get_session() as session:
        rows = fetch_all(
            session,
            """
            SELECT id, token_jti, current_tenant_id, current_project_id, expires_at, created_at, updated_at
            FROM user_sessions
            WHERE user_id = %s
              AND expires_at > now()
              AND NOT EXISTS (
                  SELECT 1
                  FROM revoked_tokens
                  WHERE jti = user_sessions.token_jti
                    AND expires_at > now()
              )
            ORDER BY updated_at DESC
            """,
            (current_user.id,),
        )

    return [
        UserSessionPublic(
            id=str(row["id"]),
            current_tenant_id=str(row["current_tenant_id"]),
            current_project_id=str(row["current_project_id"]) if row["current_project_id"] else None,
            is_current=row["token_jti"] == token_jti,
            expires_at=row["expires_at"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
        for row in rows
    ]


def delete_current_user_session(
    session_id: str,
    *,
    current_user: UserPublic,
) -> None:
    with get_session() as session:
        session_row = fetch_one(
            session,
            """
            DELETE FROM user_sessions
            WHERE id = %s
              AND user_id = %s
            RETURNING token_jti, current_tenant_id, expires_at
            """,
            (session_id, current_user.id),
        )
        if not session_row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found.",
            )

        execute_sql(
            session,
            """
            INSERT INTO revoked_tokens (jti, user_id, tenant_id, expires_at)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (jti) DO NOTHING
            """,
            (
                session_row["token_jti"],
                current_user.id,
                session_row["current_tenant_id"],
                session_row["expires_at"],
            ),
        )
        session.commit()


def read_current_user_preferences(*, current_user: UserPublic) -> UserPreferencePublic:
    with get_session() as session:
        row = fetch_one(
            session,
            """
            INSERT INTO user_preferences (user_id, default_tenant_id)
            VALUES (%s, %s)
            ON CONFLICT (user_id) DO UPDATE
            SET default_tenant_id = user_preferences.default_tenant_id
            RETURNING user_id, default_tenant_id, default_project_id, created_at, updated_at
            """,
            (current_user.id, current_user.current_tenant_id),
        )
        session.commit()

    assert row is not None
    return UserPreferencePublic(
        user_id=str(row["user_id"]),
        default_tenant_id=str(row["default_tenant_id"]),
        default_project_id=str(row["default_project_id"]) if row["default_project_id"] else None,
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def update_current_user_preferences(
    preferences: UserPreferenceUpdate,
    *,
    current_user: UserPublic,
) -> UserPreferencePublic:
    with get_session() as session:
        provided_fields = getattr(preferences, "model_fields_set", getattr(preferences, "__fields_set__", set()))
        existing_preferences = fetch_one(
            session,
            """
            SELECT default_project_id
            FROM user_preferences
            WHERE user_id = %s
            """,
            (current_user.id,),
        )
        default_tenant_id = preferences.default_tenant_id or current_user.current_tenant_id
        _ensure_tenant_read_access(
            session,
            current_user=current_user,
            tenant_id=default_tenant_id,
        )
        tenant_row = _tenant_row(session, default_tenant_id)
        if not tenant_row:
            raise _tenant_not_found()
        if tenant_row["archived_at"]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Archived tenant cannot be selected.",
            )

        default_project_id = (
            preferences.default_project_id
            if "default_project_id" in provided_fields
            else (existing_preferences["default_project_id"] if existing_preferences else None)
        )
        if default_project_id:
            project_row = fetch_one(
                session,
                f"""
                SELECT {PROJECT_SELECT_COLUMNS}
                FROM projects
                WHERE id = %s
                  AND tenant_id = ANY(%s)
                """,
                (default_project_id, [default_tenant_id, ROOT_TENANT_ID]),
            )
            if not project_row:
                raise _project_not_found()
            if str(project_row["tenant_id"]) not in {default_tenant_id, ROOT_TENANT_ID}:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Default project must be available in the default tenant.",
                )
            if project_row["archived_at"]:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Archived project cannot be selected.",
                )

        row = fetch_one(
            session,
            """
            INSERT INTO user_preferences (user_id, default_tenant_id, default_project_id)
            VALUES (%s, %s, %s)
            ON CONFLICT (user_id) DO UPDATE
            SET default_tenant_id = EXCLUDED.default_tenant_id,
                default_project_id = EXCLUDED.default_project_id,
                updated_at = now()
            RETURNING user_id, default_tenant_id, default_project_id, created_at, updated_at
            """,
            (current_user.id, default_tenant_id, default_project_id),
        )
        session.commit()

    assert row is not None
    return UserPreferencePublic(
        user_id=str(row["user_id"]),
        default_tenant_id=str(row["default_tenant_id"]),
        default_project_id=str(row["default_project_id"]) if row["default_project_id"] else None,
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )
