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
from backend.app.application.projects import ensure_tenant_project
from backend.app.core.config import ROOT_TENANT_ID
from backend.app.domain.tenants import (
    CurrentProjectUpdate,
    CurrentSchoolCalendarUpdate,
    CurrentSchoolUpdate,
    CurrentSchoolYearUpdate,
    CurrentTenantUpdate,
    TenantCreate,
    TenantPublic,
    TenantUpdate,
    UserPreferencePublic,
    UserPreferenceUpdate,
    UserSessionPublic,
)
from backend.app.domain.projects import ProjectPublic
from backend.app.domain.schools import SchoolCalendarPublic, SchoolPublic, SchoolYearPublic
from backend.app.domain.service import IssuePublic
from backend.app.domain.users import GroupPublic, UserPublic
from backend.app.ids import generate_ulid
from backend.app.keys import object_key
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import (
    group_from_row,
    project_from_row,
    school_calendar_from_row,
    school_from_row,
    school_year_from_row,
    tenant_from_row,
)
from backend.app.infrastructure.mappers.service import issue_from_row


TENANT_SELECT_COLUMNS = """
id, name, key, tenant_admin_group_id, tenant_users_group_id, archived_at, created_at
"""
PROJECT_SELECT_COLUMNS = "id, tenant_id, name, key, description, archived_at, created_at"
SCHOOL_SELECT_COLUMNS = "id, tenant_id, name, key, archived_at, created_at"
SCHOOL_YEAR_SELECT_COLUMNS = "id, tenant_id, name, key, start_date, end_date, archived_at, is_current, created_at"
SCHOOL_CALENDAR_SELECT_COLUMNS = "id, tenant_id, school_id, calendar_id, name, key, created_at"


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


def _school_not_found() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="School not found.",
    )


def _school_year_not_found() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="School year not found.",
    )


def _school_calendar_not_found() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="School calendar not found.",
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


def _current_school_row(session, *, current_user: UserPublic):
    current_school_id = getattr(current_user, "current_school_id", None)
    if current_school_id:
        row = fetch_one(
            session,
            f"""
            SELECT {SCHOOL_SELECT_COLUMNS}
            FROM schools
            WHERE id = %s
              AND tenant_id = %s
            """,
            (current_school_id, current_user.current_tenant_id),
        )
        if row:
            return row

    return fetch_one(
        session,
        f"""
        SELECT {SCHOOL_SELECT_COLUMNS}
        FROM schools
        WHERE tenant_id = %s
          AND archived_at IS NULL
        ORDER BY name ASC
        LIMIT 1
        """,
        (current_user.current_tenant_id,),
    )


def _current_school_year_row(session, *, current_user: UserPublic):
    current_school_year_id = getattr(current_user, "current_school_year_id", None)
    if current_school_year_id:
        row = fetch_one(
            session,
            f"""
            SELECT {SCHOOL_YEAR_SELECT_COLUMNS}
            FROM school_years
            WHERE id = %s
              AND tenant_id = %s
            """,
            (current_school_year_id, current_user.current_tenant_id),
        )
        if row:
            return row

    return fetch_one(
        session,
        f"""
        SELECT {SCHOOL_YEAR_SELECT_COLUMNS}
        FROM school_years
        WHERE tenant_id = %s
          AND archived_at IS NULL
        ORDER BY is_current DESC, start_date DESC, name ASC
        LIMIT 1
        """,
        (current_user.current_tenant_id,),
    )


def _current_school_calendar_row(session, *, current_user: UserPublic):
    current_school_calendar_id = getattr(current_user, "current_school_calendar_id", None)
    if current_school_calendar_id:
        row = fetch_one(
            session,
            f"""
            SELECT {SCHOOL_CALENDAR_SELECT_COLUMNS}
            FROM school_calendars
            WHERE id = %s
              AND tenant_id = %s
            """,
            (current_school_calendar_id, current_user.current_tenant_id),
        )
        if row:
            return row

    current_school_id = getattr(current_user, "current_school_id", None)
    current_school_year_id = getattr(current_user, "current_school_year_id", None)
    params: list[object] = [current_user.current_tenant_id]
    conditions = ["tenant_id = %s"]
    if current_school_id:
        conditions.append("school_id = %s")
        params.append(current_school_id)
    if current_school_year_id:
        conditions.append("calendar_id = %s")
        params.append(current_school_year_id)

    return fetch_one(
        session,
        f"""
        SELECT {SCHOOL_CALENDAR_SELECT_COLUMNS}
        FROM school_calendars
        WHERE {" AND ".join(conditions)}
        ORDER BY name ASC
        LIMIT 1
        """,
        tuple(params),
    )


def _ensure_school_read_access(session, *, current_user: UserPublic, school_id: str):
    row = fetch_one(
        session,
        f"""
        SELECT {SCHOOL_SELECT_COLUMNS}
        FROM schools
        WHERE id = %s
          AND tenant_id = %s
        """,
        (school_id, current_user.current_tenant_id),
    )
    if not row:
        raise _school_not_found()
    return row


def _ensure_school_year_read_access(session, *, current_user: UserPublic, school_year_id: str):
    row = fetch_one(
        session,
        f"""
        SELECT {SCHOOL_YEAR_SELECT_COLUMNS}
        FROM school_years
        WHERE id = %s
          AND tenant_id = %s
        """,
        (school_year_id, current_user.current_tenant_id),
    )
    if not row:
        raise _school_year_not_found()
    return row


def _ensure_school_calendar_read_access(session, *, current_user: UserPublic, school_calendar_id: str):
    row = fetch_one(
        session,
        f"""
        SELECT {SCHOOL_CALENDAR_SELECT_COLUMNS}
        FROM school_calendars
        WHERE id = %s
          AND tenant_id = %s
        """,
        (school_calendar_id, current_user.current_tenant_id),
    )
    if not row:
        raise _school_calendar_not_found()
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
                INSERT INTO tenants (id, name, key)
                VALUES (%s, %s, %s)
                RETURNING id, name, key, created_at
                """,
                (generate_ulid(), tenant.name.strip(), object_key(tenant.key, tenant.name)),
            )

            tenant_admin_group_id, tenant_users_group_id = ensure_tenant_default_groups(
                session,
                str(created_tenant_row["id"]),
            )
            tenant_project_row = ensure_tenant_project(session, str(created_tenant_row["id"]))

            execute_sql(
                session,
                """
                INSERT INTO user_preferences (user_id, default_tenant_id, default_project_id)
                VALUES (%s, %s, %s)
                ON CONFLICT (user_id) DO UPDATE
                SET default_tenant_id = EXCLUDED.default_tenant_id,
                    default_project_id = EXCLUDED.default_project_id,
                    updated_at = now()
                """,
                (current_user.id, created_tenant_row["id"], tenant_project_row["id"]),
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
        if tenant.name is None and tenant.key is None:
            return tenant_from_row(row)
        name = tenant.name.strip() if tenant.name is not None else row["name"]
        key = object_key(tenant.key, name) if tenant.key is not None else row["key"]

        updated_tenant_row = None
        try:
            updated_tenant_row = fetch_one(
                session,
                f"""
                UPDATE tenants
                SET name = %s, key = %s, updated_at = now()
                WHERE id = %s
                RETURNING {TENANT_SELECT_COLUMNS}
                """,
                (name, key, tenant_id),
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
                default_school_id = NULL,
                default_school_year_id = NULL,
                default_school_calendar_id = NULL,
                updated_at = now()
            """,
            (current_user.id, selection.tenant_id),
        )
        execute_sql(
            session,
            """
            INSERT INTO user_sessions (
                id,
                user_id,
                token_jti,
                current_tenant_id,
                current_project_id,
                current_school_id,
                current_school_year_id,
                current_school_calendar_id,
                expires_at
            )
            VALUES (%s, %s, %s, %s, NULL, NULL, NULL, NULL, %s)
            ON CONFLICT (token_jti) DO UPDATE
            SET current_tenant_id = EXCLUDED.current_tenant_id,
                current_project_id = NULL,
                current_school_id = NULL,
                current_school_year_id = NULL,
                current_school_calendar_id = NULL,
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


def list_current_user_schools(*, current_user: UserPublic) -> list[SchoolPublic]:
    with get_session() as session:
        return [
            school_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {SCHOOL_SELECT_COLUMNS}
                FROM schools
                WHERE tenant_id = %s
                  AND archived_at IS NULL
                ORDER BY name ASC
                """,
                (current_user.current_tenant_id,),
            )
        ]


def read_current_school(*, current_user: UserPublic) -> SchoolPublic:
    with get_session() as session:
        row = _current_school_row(session, current_user=current_user)
        if not row:
            raise _school_not_found()

        return school_from_row(row)


def set_current_school(
    selection: CurrentSchoolUpdate,
    *,
    current_user: UserPublic,
    token_jti: str,
    expires_at: datetime,
) -> SchoolPublic:
    with get_session() as session:
        row = _ensure_school_read_access(
            session,
            current_user=current_user,
            school_id=selection.school_id,
        )
        if row["archived_at"]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Archived school cannot be selected.",
            )

        execute_sql(
            session,
            """
            INSERT INTO user_preferences (user_id, default_tenant_id, default_school_id)
            VALUES (%s, %s, %s)
            ON CONFLICT (user_id) DO UPDATE
            SET default_school_id = EXCLUDED.default_school_id,
                default_school_calendar_id = NULL,
                updated_at = now()
            """,
            (current_user.id, current_user.current_tenant_id, selection.school_id),
        )
        execute_sql(
            session,
            """
            INSERT INTO user_sessions (
                id,
                user_id,
                token_jti,
                current_tenant_id,
                current_school_id,
                current_school_calendar_id,
                expires_at
            )
            VALUES (%s, %s, %s, %s, %s, NULL, %s)
            ON CONFLICT (token_jti) DO UPDATE
            SET current_school_id = EXCLUDED.current_school_id,
                current_school_calendar_id = NULL,
                expires_at = EXCLUDED.expires_at,
                updated_at = now()
            """,
            (
                generate_ulid(),
                current_user.id,
                token_jti,
                current_user.current_tenant_id,
                selection.school_id,
                expires_at,
            ),
        )
        session.commit()

        return school_from_row(row)


def list_current_user_school_years(*, current_user: UserPublic) -> list[SchoolYearPublic]:
    with get_session() as session:
        return [
            school_year_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {SCHOOL_YEAR_SELECT_COLUMNS}
                FROM school_years
                WHERE tenant_id = %s
                  AND archived_at IS NULL
                ORDER BY is_current DESC, start_date DESC, name ASC
                """,
                (current_user.current_tenant_id,),
            )
        ]


def read_current_school_year(*, current_user: UserPublic) -> SchoolYearPublic:
    with get_session() as session:
        row = _current_school_year_row(session, current_user=current_user)
        if not row:
            raise _school_year_not_found()

        return school_year_from_row(row)


def set_current_school_year(
    selection: CurrentSchoolYearUpdate,
    *,
    current_user: UserPublic,
    token_jti: str,
    expires_at: datetime,
) -> SchoolYearPublic:
    with get_session() as session:
        row = _ensure_school_year_read_access(
            session,
            current_user=current_user,
            school_year_id=selection.school_year_id,
        )
        if row["archived_at"]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Archived school year cannot be selected.",
            )

        execute_sql(
            session,
            """
            INSERT INTO user_preferences (user_id, default_tenant_id, default_school_year_id)
            VALUES (%s, %s, %s)
            ON CONFLICT (user_id) DO UPDATE
            SET default_school_year_id = EXCLUDED.default_school_year_id,
                default_school_calendar_id = NULL,
                updated_at = now()
            """,
            (current_user.id, current_user.current_tenant_id, selection.school_year_id),
        )
        execute_sql(
            session,
            """
            INSERT INTO user_sessions (
                id,
                user_id,
                token_jti,
                current_tenant_id,
                current_school_year_id,
                current_school_calendar_id,
                expires_at
            )
            VALUES (%s, %s, %s, %s, %s, NULL, %s)
            ON CONFLICT (token_jti) DO UPDATE
            SET current_school_year_id = EXCLUDED.current_school_year_id,
                current_school_calendar_id = NULL,
                expires_at = EXCLUDED.expires_at,
                updated_at = now()
            """,
            (
                generate_ulid(),
                current_user.id,
                token_jti,
                current_user.current_tenant_id,
                selection.school_year_id,
                expires_at,
            ),
        )
        session.commit()

        return school_year_from_row(row)


def list_current_user_school_calendars(*, current_user: UserPublic) -> list[SchoolCalendarPublic]:
    with get_session() as session:
        params: list[object] = [current_user.current_tenant_id]
        conditions = ["sc.tenant_id = %s"]
        if getattr(current_user, "current_school_id", None):
            conditions.append("sc.school_id = %s")
            params.append(current_user.current_school_id)
        if getattr(current_user, "current_school_year_id", None):
            conditions.append("sc.calendar_id = %s")
            params.append(current_user.current_school_year_id)

        return [
            school_calendar_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT
                    sc.id,
                    sc.tenant_id,
                    sc.school_id,
                    sc.calendar_id,
                    sc.name,
                    sc.key,
                    sc.created_at
                FROM school_calendars sc
                JOIN schools s ON s.id = sc.school_id
                JOIN school_years sy ON sy.id = sc.calendar_id
                WHERE {" AND ".join(conditions)}
                  AND s.archived_at IS NULL
                  AND sy.archived_at IS NULL
                ORDER BY sc.name ASC
                """,
                tuple(params),
            )
        ]


def read_current_school_calendar(*, current_user: UserPublic) -> SchoolCalendarPublic:
    with get_session() as session:
        row = _current_school_calendar_row(session, current_user=current_user)
        if not row:
            raise _school_calendar_not_found()

        return school_calendar_from_row(row)


def set_current_school_calendar(
    selection: CurrentSchoolCalendarUpdate,
    *,
    current_user: UserPublic,
    token_jti: str,
    expires_at: datetime,
) -> SchoolCalendarPublic:
    with get_session() as session:
        row = _ensure_school_calendar_read_access(
            session,
            current_user=current_user,
            school_calendar_id=selection.school_calendar_id,
        )
        if getattr(current_user, "current_school_id", None) and str(row["school_id"]) != current_user.current_school_id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="School calendar must match the current school.",
            )
        if (
            getattr(current_user, "current_school_year_id", None)
            and str(row["calendar_id"]) != current_user.current_school_year_id
        ):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="School calendar must match the current school year.",
            )

        execute_sql(
            session,
            """
            INSERT INTO user_preferences (user_id, default_tenant_id, default_school_calendar_id)
            VALUES (%s, %s, %s)
            ON CONFLICT (user_id) DO UPDATE
            SET default_school_calendar_id = EXCLUDED.default_school_calendar_id,
                updated_at = now()
            """,
            (current_user.id, current_user.current_tenant_id, selection.school_calendar_id),
        )
        execute_sql(
            session,
            """
            INSERT INTO user_sessions (
                id,
                user_id,
                token_jti,
                current_tenant_id,
                current_school_calendar_id,
                expires_at
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (token_jti) DO UPDATE
            SET current_school_calendar_id = EXCLUDED.current_school_calendar_id,
                expires_at = EXCLUDED.expires_at,
                updated_at = now()
            """,
            (
                generate_ulid(),
                current_user.id,
                token_jti,
                current_user.current_tenant_id,
                selection.school_calendar_id,
                expires_at,
            ),
        )
        session.commit()

        return school_calendar_from_row(row)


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
            SELECT
                id,
                token_jti,
                current_tenant_id,
                current_project_id,
                current_school_id,
                current_school_year_id,
                current_school_calendar_id,
                expires_at,
                created_at,
                updated_at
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
            current_school_id=str(row["current_school_id"]) if row["current_school_id"] else None,
            current_school_year_id=str(row["current_school_year_id"]) if row["current_school_year_id"] else None,
            current_school_calendar_id=(
                str(row["current_school_calendar_id"]) if row["current_school_calendar_id"] else None
            ),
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
            RETURNING
                user_id,
                default_tenant_id,
                default_project_id,
                default_school_id,
                default_school_year_id,
                default_school_calendar_id,
                created_at,
                updated_at
            """,
            (current_user.id, current_user.current_tenant_id),
        )
        session.commit()

    assert row is not None
    return UserPreferencePublic(
        user_id=str(row["user_id"]),
        default_tenant_id=str(row["default_tenant_id"]),
        default_project_id=str(row["default_project_id"]) if row["default_project_id"] else None,
        default_school_id=str(row["default_school_id"]) if row["default_school_id"] else None,
        default_school_year_id=str(row["default_school_year_id"]) if row["default_school_year_id"] else None,
        default_school_calendar_id=(
            str(row["default_school_calendar_id"]) if row["default_school_calendar_id"] else None
        ),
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
            SELECT
                default_tenant_id,
                default_project_id,
                default_school_id,
                default_school_year_id,
                default_school_calendar_id
            FROM user_preferences
            WHERE user_id = %s
            """,
            (current_user.id,),
        )
        default_tenant_id = preferences.default_tenant_id or current_user.current_tenant_id
        existing_default_tenant_id = (
            str(existing_preferences["default_tenant_id"]) if existing_preferences else current_user.current_tenant_id
        )
        default_tenant_changed = default_tenant_id != existing_default_tenant_id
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
            else (None if default_tenant_changed else (existing_preferences["default_project_id"] if existing_preferences else None))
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

        default_school_id = (
            preferences.default_school_id
            if "default_school_id" in provided_fields
            else (None if default_tenant_changed else (existing_preferences["default_school_id"] if existing_preferences else None))
        )
        if default_school_id:
            school_row = fetch_one(
                session,
                f"""
                SELECT {SCHOOL_SELECT_COLUMNS}
                FROM schools
                WHERE id = %s
                  AND tenant_id = %s
                """,
                (default_school_id, default_tenant_id),
            )
            if not school_row:
                raise _school_not_found()
            if school_row["archived_at"]:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Archived school cannot be selected.",
                )

        default_school_year_id = (
            preferences.default_school_year_id
            if "default_school_year_id" in provided_fields
            else (None if default_tenant_changed else (existing_preferences["default_school_year_id"] if existing_preferences else None))
        )
        if default_school_year_id:
            school_year_row = fetch_one(
                session,
                f"""
                SELECT {SCHOOL_YEAR_SELECT_COLUMNS}
                FROM school_years
                WHERE id = %s
                  AND tenant_id = %s
                """,
                (default_school_year_id, default_tenant_id),
            )
            if not school_year_row:
                raise _school_year_not_found()
            if school_year_row["archived_at"]:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Archived school year cannot be selected.",
                )

        default_school_calendar_id = (
            preferences.default_school_calendar_id
            if "default_school_calendar_id" in provided_fields
            else (None if default_tenant_changed else (existing_preferences["default_school_calendar_id"] if existing_preferences else None))
        )
        if default_school_calendar_id:
            school_calendar_row = fetch_one(
                session,
                f"""
                SELECT {SCHOOL_CALENDAR_SELECT_COLUMNS}
                FROM school_calendars
                WHERE id = %s
                  AND tenant_id = %s
                """,
                (default_school_calendar_id, default_tenant_id),
            )
            if not school_calendar_row:
                raise _school_calendar_not_found()
            if default_school_id and str(school_calendar_row["school_id"]) != default_school_id:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Default school calendar must match the default school.",
                )
            if default_school_year_id and str(school_calendar_row["calendar_id"]) != default_school_year_id:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Default school calendar must match the default school year.",
                )

        row = fetch_one(
            session,
            """
            INSERT INTO user_preferences (
                user_id,
                default_tenant_id,
                default_project_id,
                default_school_id,
                default_school_year_id,
                default_school_calendar_id
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (user_id) DO UPDATE
            SET default_tenant_id = EXCLUDED.default_tenant_id,
                default_project_id = EXCLUDED.default_project_id,
                default_school_id = EXCLUDED.default_school_id,
                default_school_year_id = EXCLUDED.default_school_year_id,
                default_school_calendar_id = EXCLUDED.default_school_calendar_id,
                updated_at = now()
            RETURNING
                user_id,
                default_tenant_id,
                default_project_id,
                default_school_id,
                default_school_year_id,
                default_school_calendar_id,
                created_at,
                updated_at
            """,
            (
                current_user.id,
                default_tenant_id,
                default_project_id,
                default_school_id,
                default_school_year_id,
                default_school_calendar_id,
            ),
        )
        session.commit()

    assert row is not None
    return UserPreferencePublic(
        user_id=str(row["user_id"]),
        default_tenant_id=str(row["default_tenant_id"]),
        default_project_id=str(row["default_project_id"]) if row["default_project_id"] else None,
        default_school_id=str(row["default_school_id"]) if row["default_school_id"] else None,
        default_school_year_id=str(row["default_school_year_id"]) if row["default_school_year_id"] else None,
        default_school_calendar_id=(
            str(row["default_school_calendar_id"]) if row["default_school_calendar_id"] else None
        ),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )
