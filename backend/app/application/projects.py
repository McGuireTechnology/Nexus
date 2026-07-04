from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application import service as service_use_cases
from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.core.config import ROOT_TENANT_ID
from backend.app.domain.projects import ProjectCreate, ProjectPublic, ProjectUpdate
from backend.app.domain.service import IssueCreate, IssuePublic
from backend.app.domain.users import GroupPublic, UserPublic
from backend.app.ids import generate_ulid
from backend.app.keys import object_key
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import group_from_row, project_from_row
from backend.app.infrastructure.mappers.service import issue_from_row


PROJECT_SELECT_COLUMNS = "id, tenant_id, name, key, description, archived_at, created_at"
TENANT_PROJECT_NAME = "Tenant Project"
TENANT_PROJECT_KEY = "TENANT"
TENANT_PROJECT_DESCRIPTION = "Default project for tenant-level work."


def _project_not_found() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")


def ensure_tenant_project(session, tenant_id: str):
    row = fetch_one(
        session,
        f"""
        INSERT INTO projects (id, tenant_id, name, key, description)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (tenant_id, name) DO UPDATE
        SET key = EXCLUDED.key,
            description = COALESCE(projects.description, EXCLUDED.description),
            updated_at = now()
        RETURNING {PROJECT_SELECT_COLUMNS}
        """,
        (
            generate_ulid(),
            tenant_id,
            TENANT_PROJECT_NAME,
            TENANT_PROJECT_KEY,
            TENANT_PROJECT_DESCRIPTION,
        ),
    )
    if not row:
        raise _project_not_found()
    return row


def _read_project_for_write(session, *, project_id: str, tenant_id: str):
    row = fetch_one(
        session,
        f"""
        SELECT {PROJECT_SELECT_COLUMNS}
        FROM projects
        WHERE id = %s
        """,
        (project_id,),
    )
    if not row:
        raise _project_not_found()
    if str(row["tenant_id"]) != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Selected tenant filter does not match this project.",
        )
    return row


def list_projects(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[ProjectPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            project_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {PROJECT_SELECT_COLUMNS}
                FROM projects
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_project(
    project: ProjectCreate,
    *,
    current_user: UserPublic,
) -> ProjectPublic:
    with get_session() as session:
        created_project_row = None
        try:
            created_project_row = fetch_one(
                session,
                f"""
                INSERT INTO projects (id, tenant_id, name, key, description)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING {PROJECT_SELECT_COLUMNS}
                """,
                (
                    generate_ulid(),
                    current_user.current_tenant_id,
                    project.name.strip(),
                    object_key(project.key, project.name),
                    project.description.strip() if project.description else None,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A project with that name already exists.",
                foreign_key_message="Tenant does not exist.",
                check_message="Project values are invalid.",
            )

        assert created_project_row is not None
        return project_from_row(created_project_row)


def read_project(
    project_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> ProjectPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            f"""
            SELECT {PROJECT_SELECT_COLUMNS}
            FROM projects
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (project_id, tenant_scope_ids),
        )
        if not row:
            raise _project_not_found()

        return project_from_row(row)


def update_project(
    project_id: str,
    project: ProjectUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> ProjectPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = _read_project_for_write(session, project_id=project_id, tenant_id=tenant_id)
        provided_fields = getattr(project, "model_fields_set", getattr(project, "__fields_set__", set()))
        name = project.name.strip() if project.name is not None else existing["name"]
        key = object_key(project.key, name) if project.key is not None else existing["key"]
        description = (
            project.description.strip()
            if project.description
            else (None if "description" in provided_fields else existing["description"])
        )

        updated_project_row = None
        try:
            updated_project_row = fetch_one(
                session,
                f"""
                UPDATE projects
                SET name = %s, key = %s, description = %s, updated_at = now()
                WHERE id = %s AND tenant_id = %s
                RETURNING {PROJECT_SELECT_COLUMNS}
                """,
                (name, key, description, project_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A project with that name already exists.",
                check_message="Project values are invalid.",
            )

        assert updated_project_row is not None
        return project_from_row(updated_project_row)


def delete_project(
    project_id: str,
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
        _read_project_for_write(session, project_id=project_id, tenant_id=tenant_id)
        try:
            execute_sql(
                session,
                "DELETE FROM projects WHERE id = %s AND tenant_id = %s",
                (project_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Project cannot be deleted while referenced by other records.",
            )


def set_project_archived(
    project_id: str,
    *,
    archived: bool,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> ProjectPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        _read_project_for_write(session, project_id=project_id, tenant_id=tenant_id)
        archived_expression = "COALESCE(archived_at, now())" if archived else "NULL"
        row = fetch_one(
            session,
            f"""
            UPDATE projects
            SET archived_at = {archived_expression}, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {PROJECT_SELECT_COLUMNS}
            """,
            (project_id, tenant_id),
        )
        session.commit()
        assert row is not None
        return project_from_row(row)


def list_project_issues(
    project_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[IssuePublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        project_row = fetch_one(
            session,
            "SELECT id FROM projects WHERE id = %s AND tenant_id = ANY(%s)",
            (project_id, tenant_scope_ids),
        )
        if not project_row:
            raise _project_not_found()

        return [
            issue_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {service_use_cases.ISSUE_SELECT_COLUMNS}
                FROM issues
                WHERE project_id = %s AND tenant_id = ANY(%s)
                ORDER BY opened_at DESC, created_at DESC
                """,
                (project_id, tenant_scope_ids),
            )
        ]


def list_project_groups(
    project_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[GroupPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        project_row = fetch_one(
            session,
            "SELECT id FROM projects WHERE id = %s AND tenant_id = ANY(%s)",
            (project_id, tenant_scope_ids),
        )
        if not project_row:
            raise _project_not_found()

        return [
            group_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, project_id, name, archived_at, created_at
                FROM user_groups
                WHERE project_id = %s
                  AND tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (project_id, tenant_scope_ids),
            )
        ]


def create_project_issue(
    project_id: str,
    issue: IssueCreate,
    *,
    current_user: UserPublic,
) -> IssuePublic:
    with get_session() as session:
        project_row = fetch_one(
            session,
            "SELECT id FROM projects WHERE id = %s AND tenant_id = ANY(%s)",
            (project_id, [current_user.current_tenant_id, ROOT_TENANT_ID]),
        )
        if not project_row:
            raise _project_not_found()

    return service_use_cases.create_issue(
        issue,
        current_user=current_user,
        project_id=project_id,
    )
