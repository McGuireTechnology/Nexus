from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.domain.service import (
    IssueAttachmentCreate,
    IssueAttachmentPublic,
    IssueCatalogCreate,
    IssueCatalogPublic,
    IssueCatalogUpdate,
    IssueCommentCreate,
    IssueCommentPublic,
    IssueCreate,
    IssueCreateType,
    IssueHistoryPublic,
    IssueLinkCreate,
    IssueLinkPublic,
    IssuePublic,
    IssueScreenFieldCreate,
    IssueScreenFieldPublic,
    IssueScreenFieldUpdate,
    IssueTransitionCreate,
    IssueUpdate,
    IssueWatcherCreate,
    IssueWatcherPublic,
    IssueWorkflowStatusCreate,
    IssueWorkflowStatusPublic,
    IssueWorkflowStatusUpdate,
    IssueWorkflowTransitionCreate,
    IssueWorkflowTransitionPublic,
    IssueWorkflowTransitionUpdate,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import (
    issue_attachment_from_row,
    issue_catalog_from_row,
    issue_comment_from_row,
    issue_from_row,
    issue_history_from_row,
    issue_link_from_row,
    issue_screen_field_from_row,
    issue_watcher_from_row,
    issue_workflow_status_from_row,
    issue_workflow_transition_from_row,
)


SUBTYPE_PATHS: dict[str, IssueCreateType] = {
    "known-problems": "known_problem",
    "service-requests": "service_request",
    "changes": "change",
    "post-incident-analysis": "post_incident_analysis",
    "incidents": "incident",
}

ISSUE_SELECT_COLUMNS = """
id, tenant_id, project_id, issue_type, title, description, status, priority,
opened_at, closed_at, archived_at, created_at
"""
CATALOG_SELECT_COLUMNS = "id, tenant_id, name, description, created_at"

CATALOG_TABLES = {
    "issue-types": "issue_types",
    "issue-statuses": "issue_statuses",
    "issue-priorities": "issue_priorities",
    "issue-workflows": "issue_workflows",
    "issue-link-types": "issue_link_types",
    "issue-fields": "issue_fields",
    "issue-screens": "issue_screens",
}


def _normalize_datetime(value: datetime | None) -> datetime | None:
    if value and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def _issue_not_found() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Issue not found.")


def _read_issue_for_write(session, *, issue_id: str, tenant_id: str):
    row = fetch_one(
        session,
        """
        SELECT id, tenant_id, status
        FROM issues
        WHERE id = %s
        """,
        (issue_id,),
    )
    if not row:
        raise _issue_not_found()
    if str(row["tenant_id"]) != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Selected tenant filter does not match this issue.",
        )
    return row


def _ensure_issue_exists(session, *, issue_id: str, tenant_id: str) -> None:
    row = fetch_one(
        session,
        "SELECT id FROM issues WHERE id = %s AND tenant_id = %s",
        (issue_id, tenant_id),
    )
    if not row:
        raise _issue_not_found()


def _add_issue_history(session, *, tenant_id: str, issue_id: str, event_type: str, details: str | None = None):
    execute_sql(
        session,
        """
        INSERT INTO issue_history (id, tenant_id, issue_id, event_type, details)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (generate_ulid(), tenant_id, issue_id, event_type, details),
    )


def _prepare_issue_values(issue: IssueCreate | IssueUpdate, *, existing=None, forced_type: str | None = None):
    provided_fields = getattr(issue, "model_fields_set", getattr(issue, "__fields_set__", set()))
    project_id = issue.project_id if "project_id" in provided_fields or existing is None else existing["project_id"]
    issue_type = forced_type or issue.issue_type or (existing["issue_type"] if existing else "service_request")
    title = issue.title.strip() if issue.title is not None else existing["title"]
    description = (
        issue.description.strip()
        if issue.description
        else (None if "description" in provided_fields or existing is None else existing["description"])
    )
    issue_status = issue.status or (existing["status"] if existing else "open")
    priority = issue.priority or (existing["priority"] if existing else "normal")
    opened_at = _normalize_datetime(issue.opened_at) or (existing["opened_at"] if existing else datetime.now(timezone.utc))
    closed_at = _normalize_datetime(issue.closed_at) if "closed_at" in provided_fields else (existing["closed_at"] if existing else None)

    if closed_at and closed_at < opened_at:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Closed time must be at or after opened time.")
    if issue_status == "resolved" and not closed_at:
        closed_at = datetime.now(timezone.utc)
    if closed_at and issue_status != "resolved":
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Closed time requires status resolved.")
    return project_id, issue_type, title, description, issue_status, priority, opened_at, closed_at


def list_issues(*, tenant_filter: str | None, current_user: UserPublic, issue_type: IssueCreateType | None = None) -> list[IssuePublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        params: tuple = (tenant_scope_ids,)
        issue_type_clause = ""
        if issue_type:
            issue_type_clause = "AND issue_type = %s"
            params = (tenant_scope_ids, issue_type)
        return [
            issue_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {ISSUE_SELECT_COLUMNS}
                FROM issues
                WHERE tenant_id = ANY(%s)
                {issue_type_clause}
                ORDER BY opened_at DESC, created_at DESC
                """,
                params,
            )
        ]


def create_issue(
    issue: IssueCreate,
    *,
    current_user: UserPublic,
    issue_type: IssueCreateType | None = None,
    project_id: str | None = None,
) -> IssuePublic:
    (
        issue_project_id,
        effective_type,
        title,
        description,
        issue_status,
        priority,
        opened_at,
        closed_at,
    ) = _prepare_issue_values(issue, forced_type=issue_type)
    issue_project_id = project_id if project_id is not None else issue_project_id
    with get_session() as session:
        ensure_tenant_record_exists(session, table="projects", record_id=issue_project_id, tenant_id=current_user.current_tenant_id, missing_message="Project does not exist.", include_root_shared=True)
        row = None
        try:
            row = fetch_one(
                session,
                f"""
                INSERT INTO issues (id, tenant_id, project_id, issue_type, title, description, status, priority, opened_at, closed_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING {ISSUE_SELECT_COLUMNS}
                """,
                (generate_ulid(), current_user.current_tenant_id, issue_project_id, effective_type, title, description, issue_status, priority, opened_at, closed_at),
            )
            _add_issue_history(session, tenant_id=current_user.current_tenant_id, issue_id=str(row["id"]), event_type="created")
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(exc, foreign_key_message="Tenant or project does not exist.", check_message="Issue values are invalid.")
        assert row is not None
        return issue_from_row(row)


def read_issue(issue_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> IssuePublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        row = fetch_one(session, f"SELECT {ISSUE_SELECT_COLUMNS} FROM issues WHERE id = %s AND tenant_id = ANY(%s)", (issue_id, tenant_scope_ids))
        if not row:
            raise _issue_not_found()
        return issue_from_row(row)


def update_issue(issue_id: str, issue: IssueUpdate, *, tenant_filter: str | None, current_user: UserPublic) -> IssuePublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = fetch_one(session, f"SELECT {ISSUE_SELECT_COLUMNS} FROM issues WHERE id = %s", (issue_id,))
        if not existing:
            raise _issue_not_found()
        if str(existing["tenant_id"]) != tenant_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Selected tenant filter does not match this issue.")
        project_id, issue_type, title, description, issue_status, priority, opened_at, closed_at = _prepare_issue_values(issue, existing=existing)
        ensure_tenant_record_exists(session, table="projects", record_id=project_id, tenant_id=tenant_id, missing_message="Project does not exist.", include_root_shared=True)
        row = fetch_one(
            session,
            f"""
            UPDATE issues
            SET project_id = %s, issue_type = %s, title = %s, description = %s,
                status = %s, priority = %s, opened_at = %s, closed_at = %s, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {ISSUE_SELECT_COLUMNS}
            """,
            (project_id, issue_type, title, description, issue_status, priority, opened_at, closed_at, issue_id, tenant_id),
        )
        _add_issue_history(session, tenant_id=tenant_id, issue_id=issue_id, event_type="updated")
        session.commit()
        assert row is not None
        return issue_from_row(row)


def delete_issue(issue_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> None:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        _read_issue_for_write(session, issue_id=issue_id, tenant_id=tenant_id)
        execute_sql(session, "DELETE FROM issues WHERE id = %s AND tenant_id = %s", (issue_id, tenant_id))
        session.commit()


def set_issue_archived(issue_id: str, *, archived: bool, tenant_filter: str | None, current_user: UserPublic) -> IssuePublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        _read_issue_for_write(session, issue_id=issue_id, tenant_id=tenant_id)
        archived_expression = "COALESCE(archived_at, now())" if archived else "NULL"
        row = fetch_one(session, f"UPDATE issues SET archived_at = {archived_expression}, updated_at = now() WHERE id = %s AND tenant_id = %s RETURNING {ISSUE_SELECT_COLUMNS}", (issue_id, tenant_id))
        _add_issue_history(session, tenant_id=tenant_id, issue_id=issue_id, event_type="archived" if archived else "restored")
        session.commit()
        assert row is not None
        return issue_from_row(row)


def list_issue_transitions(issue_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> list[IssueWorkflowTransitionPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        issue = fetch_one(session, "SELECT id, tenant_id, status FROM issues WHERE id = %s AND tenant_id = ANY(%s)", (issue_id, tenant_scope_ids))
        if not issue:
            raise _issue_not_found()
        return [
            issue_workflow_transition_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT t.id, t.tenant_id, t.workflow_id, t.from_status_id, t.to_status_id, t.name, t.created_at
                FROM issue_workflow_transitions t
                LEFT JOIN issue_statuses s ON s.id = t.from_status_id
                WHERE t.tenant_id = %s
                  AND (t.from_status_id IS NULL OR s.name = %s)
                ORDER BY t.name ASC
                """,
                (issue["tenant_id"], issue["status"]),
            )
        ]


def transition_issue(issue_id: str, transition: IssueTransitionCreate, *, tenant_filter: str | None, current_user: UserPublic) -> IssuePublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        _read_issue_for_write(session, issue_id=issue_id, tenant_id=tenant_id)
        next_status = transition.status
        if transition.transition_id:
            transition_row = fetch_one(
                session,
                """
                SELECT s.name
                FROM issue_workflow_transitions t
                JOIN issue_statuses s ON s.id = t.to_status_id
                WHERE t.id = %s AND t.tenant_id = %s
                """,
                (transition.transition_id, tenant_id),
            )
            if not transition_row:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transition not found.")
            next_status = transition_row["name"]
        if not next_status:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Provide transition_id or status.")
        row = fetch_one(session, f"UPDATE issues SET status = %s, updated_at = now() WHERE id = %s AND tenant_id = %s RETURNING {ISSUE_SELECT_COLUMNS}", (next_status, issue_id, tenant_id))
        _add_issue_history(session, tenant_id=tenant_id, issue_id=issue_id, event_type="transitioned", details=next_status)
        session.commit()
        assert row is not None
        return issue_from_row(row)


def _list_issue_child(issue_id: str, *, tenant_filter: str | None, current_user: UserPublic, table: str, mapper, order_by: str = "created_at DESC"):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        _ensure_issue_visible(session, issue_id=issue_id, tenant_scope_ids=tenant_scope_ids)
        rows = fetch_all(session, f"SELECT * FROM {table} WHERE issue_id = %s AND tenant_id = ANY(%s) ORDER BY {order_by}", (issue_id, tenant_scope_ids))
        return [mapper(row) for row in rows]


def _ensure_issue_visible(session, *, issue_id: str, tenant_scope_ids: list[str]) -> None:
    row = fetch_one(session, "SELECT id FROM issues WHERE id = %s AND tenant_id = ANY(%s)", (issue_id, tenant_scope_ids))
    if not row:
        raise _issue_not_found()


def list_issue_comments(issue_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> list[IssueCommentPublic]:
    return _list_issue_child(issue_id, tenant_filter=tenant_filter, current_user=current_user, table="issue_comments", mapper=issue_comment_from_row)


def create_issue_comment(issue_id: str, comment: IssueCommentCreate, *, current_user: UserPublic) -> IssueCommentPublic:
    with get_session() as session:
        tenant_id = current_user.current_tenant_id
        _ensure_issue_exists(session, issue_id=issue_id, tenant_id=tenant_id)
        row = fetch_one(session, "INSERT INTO issue_comments (id, tenant_id, issue_id, user_id, body) VALUES (%s, %s, %s, %s, %s) RETURNING *", (generate_ulid(), tenant_id, issue_id, current_user.id, comment.body.strip()))
        _add_issue_history(session, tenant_id=tenant_id, issue_id=issue_id, event_type="commented")
        session.commit()
        assert row is not None
        return issue_comment_from_row(row)


def list_issue_attachments(issue_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> list[IssueAttachmentPublic]:
    return _list_issue_child(issue_id, tenant_filter=tenant_filter, current_user=current_user, table="issue_attachments", mapper=issue_attachment_from_row)


def create_issue_attachment(issue_id: str, attachment: IssueAttachmentCreate, *, current_user: UserPublic) -> IssueAttachmentPublic:
    with get_session() as session:
        tenant_id = current_user.current_tenant_id
        _ensure_issue_exists(session, issue_id=issue_id, tenant_id=tenant_id)
        row = fetch_one(session, "INSERT INTO issue_attachments (id, tenant_id, issue_id, file_name, url, content_type) VALUES (%s, %s, %s, %s, %s, %s) RETURNING *", (generate_ulid(), tenant_id, issue_id, attachment.file_name.strip(), attachment.url, attachment.content_type))
        _add_issue_history(session, tenant_id=tenant_id, issue_id=issue_id, event_type="attached")
        session.commit()
        assert row is not None
        return issue_attachment_from_row(row)


def list_issue_links(issue_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> list[IssueLinkPublic]:
    return _list_issue_child(issue_id, tenant_filter=tenant_filter, current_user=current_user, table="issue_links", mapper=issue_link_from_row)


def create_issue_link(issue_id: str, link: IssueLinkCreate, *, current_user: UserPublic) -> IssueLinkPublic:
    with get_session() as session:
        tenant_id = current_user.current_tenant_id
        _ensure_issue_exists(session, issue_id=issue_id, tenant_id=tenant_id)
        _ensure_issue_exists(session, issue_id=link.linked_issue_id, tenant_id=tenant_id)
        if issue_id == link.linked_issue_id:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Issue cannot link to itself.")
        ensure_tenant_record_exists(session, table="issue_link_types", record_id=link.link_type_id, tenant_id=tenant_id, missing_message="Issue link type does not exist.")
        row = fetch_one(session, "INSERT INTO issue_links (id, tenant_id, issue_id, linked_issue_id, link_type_id) VALUES (%s, %s, %s, %s, %s) ON CONFLICT (tenant_id, issue_id, linked_issue_id, link_type_id) DO UPDATE SET updated_at = issue_links.updated_at RETURNING *", (generate_ulid(), tenant_id, issue_id, link.linked_issue_id, link.link_type_id))
        _add_issue_history(session, tenant_id=tenant_id, issue_id=issue_id, event_type="linked")
        session.commit()
        assert row is not None
        return issue_link_from_row(row)


def list_issue_history(issue_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> list[IssueHistoryPublic]:
    return _list_issue_child(issue_id, tenant_filter=tenant_filter, current_user=current_user, table="issue_history", mapper=issue_history_from_row)


def list_issue_activity(issue_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> list[IssueHistoryPublic]:
    return list_issue_history(issue_id, tenant_filter=tenant_filter, current_user=current_user)


def list_issue_watchers(issue_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> list[IssueWatcherPublic]:
    return _list_issue_child(issue_id, tenant_filter=tenant_filter, current_user=current_user, table="issue_watchers", mapper=issue_watcher_from_row)


def create_issue_watcher(issue_id: str, watcher: IssueWatcherCreate, *, current_user: UserPublic) -> IssueWatcherPublic:
    with get_session() as session:
        tenant_id = current_user.current_tenant_id
        _ensure_issue_exists(session, issue_id=issue_id, tenant_id=tenant_id)
        user_row = fetch_one(session, "SELECT id FROM users WHERE id = %s", (watcher.user_id,))
        if not user_row:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="User does not exist.")
        row = fetch_one(session, "INSERT INTO issue_watchers (id, tenant_id, issue_id, user_id) VALUES (%s, %s, %s, %s) ON CONFLICT (tenant_id, issue_id, user_id) DO UPDATE SET updated_at = issue_watchers.updated_at RETURNING *", (generate_ulid(), tenant_id, issue_id, watcher.user_id))
        session.commit()
        assert row is not None
        return issue_watcher_from_row(row)


def delete_issue_watcher(issue_id: str, user_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> None:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        row = fetch_one(session, "DELETE FROM issue_watchers WHERE issue_id = %s AND user_id = %s AND tenant_id = %s RETURNING id", (issue_id, user_id, tenant_id))
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Watcher not found.")
        session.commit()


def list_catalog(table: str, *, tenant_filter: str | None, current_user: UserPublic) -> list[IssueCatalogPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        return [issue_catalog_from_row(row) for row in fetch_all(session, f"SELECT {CATALOG_SELECT_COLUMNS} FROM {table} WHERE tenant_id = ANY(%s) ORDER BY name ASC", (tenant_scope_ids,))]


def create_catalog(table: str, payload: IssueCatalogCreate, *, current_user: UserPublic) -> IssueCatalogPublic:
    with get_session() as session:
        row = fetch_one(session, f"INSERT INTO {table} (id, tenant_id, name, description) VALUES (%s, %s, %s, %s) RETURNING {CATALOG_SELECT_COLUMNS}", (generate_ulid(), current_user.current_tenant_id, payload.name.strip(), payload.description.strip() if payload.description else None))
        session.commit()
        assert row is not None
        return issue_catalog_from_row(row)


def read_catalog(table: str, record_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> IssueCatalogPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        row = fetch_one(session, f"SELECT {CATALOG_SELECT_COLUMNS} FROM {table} WHERE id = %s AND tenant_id = ANY(%s)", (record_id, tenant_scope_ids))
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
        return issue_catalog_from_row(row)


def update_catalog(table: str, record_id: str, payload: IssueCatalogUpdate, *, tenant_filter: str | None, current_user: UserPublic) -> IssueCatalogPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = fetch_one(session, f"SELECT name, description FROM {table} WHERE id = %s AND tenant_id = %s", (record_id, tenant_id))
        if not existing:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
        name = payload.name.strip() if payload.name is not None else existing["name"]
        description = payload.description.strip() if payload.description else (None if payload.description is not None else existing["description"])
        row = fetch_one(session, f"UPDATE {table} SET name = %s, description = %s, updated_at = now() WHERE id = %s AND tenant_id = %s RETURNING {CATALOG_SELECT_COLUMNS}", (name, description, record_id, tenant_id))
        session.commit()
        assert row is not None
        return issue_catalog_from_row(row)


def delete_catalog(table: str, record_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> None:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        row = fetch_one(session, f"DELETE FROM {table} WHERE id = %s AND tenant_id = %s RETURNING id", (record_id, tenant_id))
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
        session.commit()


def list_workflow_statuses(*, tenant_filter: str | None, current_user: UserPublic) -> list[IssueWorkflowStatusPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        return [issue_workflow_status_from_row(row) for row in fetch_all(session, "SELECT id, tenant_id, workflow_id, status_id, created_at FROM issue_workflow_statuses WHERE tenant_id = ANY(%s) ORDER BY created_at DESC", (tenant_scope_ids,))]


def create_workflow_status(payload: IssueWorkflowStatusCreate, *, current_user: UserPublic) -> IssueWorkflowStatusPublic:
    with get_session() as session:
        row = fetch_one(session, "INSERT INTO issue_workflow_statuses (id, tenant_id, workflow_id, status_id) VALUES (%s, %s, %s, %s) RETURNING id, tenant_id, workflow_id, status_id, created_at", (generate_ulid(), current_user.current_tenant_id, payload.workflow_id, payload.status_id))
        session.commit()
        assert row is not None
        return issue_workflow_status_from_row(row)


def read_workflow_status(record_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> IssueWorkflowStatusPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        row = fetch_one(session, "SELECT id, tenant_id, workflow_id, status_id, created_at FROM issue_workflow_statuses WHERE id = %s AND tenant_id = ANY(%s)", (record_id, tenant_scope_ids))
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
        return issue_workflow_status_from_row(row)


def update_workflow_status(record_id: str, payload: IssueWorkflowStatusUpdate, *, tenant_filter: str | None, current_user: UserPublic) -> IssueWorkflowStatusPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = fetch_one(session, "SELECT workflow_id, status_id FROM issue_workflow_statuses WHERE id = %s AND tenant_id = %s", (record_id, tenant_id))
        if not existing:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
        row = fetch_one(session, "UPDATE issue_workflow_statuses SET workflow_id = %s, status_id = %s, updated_at = now() WHERE id = %s AND tenant_id = %s RETURNING id, tenant_id, workflow_id, status_id, created_at", (payload.workflow_id or existing["workflow_id"], payload.status_id or existing["status_id"], record_id, tenant_id))
        session.commit()
        assert row is not None
        return issue_workflow_status_from_row(row)


def delete_workflow_status(record_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> None:
    return delete_catalog_like("issue_workflow_statuses", record_id, tenant_filter=tenant_filter, current_user=current_user)


def delete_catalog_like(table: str, record_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> None:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        row = fetch_one(session, f"DELETE FROM {table} WHERE id = %s AND tenant_id = %s RETURNING id", (record_id, tenant_id))
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
        session.commit()


def list_workflow_transitions(*, tenant_filter: str | None, current_user: UserPublic) -> list[IssueWorkflowTransitionPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        return [issue_workflow_transition_from_row(row) for row in fetch_all(session, "SELECT id, tenant_id, workflow_id, from_status_id, to_status_id, name, created_at FROM issue_workflow_transitions WHERE tenant_id = ANY(%s) ORDER BY name ASC", (tenant_scope_ids,))]


def create_workflow_transition(payload: IssueWorkflowTransitionCreate, *, current_user: UserPublic) -> IssueWorkflowTransitionPublic:
    with get_session() as session:
        row = fetch_one(session, "INSERT INTO issue_workflow_transitions (id, tenant_id, workflow_id, from_status_id, to_status_id, name) VALUES (%s, %s, %s, %s, %s, %s) RETURNING id, tenant_id, workflow_id, from_status_id, to_status_id, name, created_at", (generate_ulid(), current_user.current_tenant_id, payload.workflow_id, payload.from_status_id, payload.to_status_id, payload.name.strip()))
        session.commit()
        assert row is not None
        return issue_workflow_transition_from_row(row)


def read_workflow_transition(record_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> IssueWorkflowTransitionPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        row = fetch_one(session, "SELECT id, tenant_id, workflow_id, from_status_id, to_status_id, name, created_at FROM issue_workflow_transitions WHERE id = %s AND tenant_id = ANY(%s)", (record_id, tenant_scope_ids))
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
        return issue_workflow_transition_from_row(row)


def update_workflow_transition(record_id: str, payload: IssueWorkflowTransitionUpdate, *, tenant_filter: str | None, current_user: UserPublic) -> IssueWorkflowTransitionPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = fetch_one(session, "SELECT workflow_id, from_status_id, to_status_id, name FROM issue_workflow_transitions WHERE id = %s AND tenant_id = %s", (record_id, tenant_id))
        if not existing:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
        row = fetch_one(session, "UPDATE issue_workflow_transitions SET workflow_id = %s, from_status_id = %s, to_status_id = %s, name = %s, updated_at = now() WHERE id = %s AND tenant_id = %s RETURNING id, tenant_id, workflow_id, from_status_id, to_status_id, name, created_at", (payload.workflow_id or existing["workflow_id"], payload.from_status_id if payload.from_status_id is not None else existing["from_status_id"], payload.to_status_id or existing["to_status_id"], payload.name.strip() if payload.name else existing["name"], record_id, tenant_id))
        session.commit()
        assert row is not None
        return issue_workflow_transition_from_row(row)


def delete_workflow_transition(record_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> None:
    return delete_catalog_like("issue_workflow_transitions", record_id, tenant_filter=tenant_filter, current_user=current_user)


def list_screen_fields(*, tenant_filter: str | None, current_user: UserPublic) -> list[IssueScreenFieldPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        return [issue_screen_field_from_row(row) for row in fetch_all(session, "SELECT id, tenant_id, screen_id, field_id, sort_order, created_at FROM issue_screen_fields WHERE tenant_id = ANY(%s) ORDER BY sort_order ASC, created_at ASC", (tenant_scope_ids,))]


def create_screen_field(payload: IssueScreenFieldCreate, *, current_user: UserPublic) -> IssueScreenFieldPublic:
    with get_session() as session:
        row = fetch_one(session, "INSERT INTO issue_screen_fields (id, tenant_id, screen_id, field_id, sort_order) VALUES (%s, %s, %s, %s, %s) RETURNING id, tenant_id, screen_id, field_id, sort_order, created_at", (generate_ulid(), current_user.current_tenant_id, payload.screen_id, payload.field_id, payload.sort_order))
        session.commit()
        assert row is not None
        return issue_screen_field_from_row(row)


def read_screen_field(record_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> IssueScreenFieldPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        row = fetch_one(session, "SELECT id, tenant_id, screen_id, field_id, sort_order, created_at FROM issue_screen_fields WHERE id = %s AND tenant_id = ANY(%s)", (record_id, tenant_scope_ids))
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
        return issue_screen_field_from_row(row)


def update_screen_field(record_id: str, payload: IssueScreenFieldUpdate, *, tenant_filter: str | None, current_user: UserPublic) -> IssueScreenFieldPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(session, requested_scope=tenant_filter, current_user=current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = fetch_one(session, "SELECT screen_id, field_id, sort_order FROM issue_screen_fields WHERE id = %s AND tenant_id = %s", (record_id, tenant_id))
        if not existing:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
        row = fetch_one(session, "UPDATE issue_screen_fields SET screen_id = %s, field_id = %s, sort_order = %s, updated_at = now() WHERE id = %s AND tenant_id = %s RETURNING id, tenant_id, screen_id, field_id, sort_order, created_at", (payload.screen_id or existing["screen_id"], payload.field_id or existing["field_id"], payload.sort_order if payload.sort_order is not None else existing["sort_order"], record_id, tenant_id))
        session.commit()
        assert row is not None
        return issue_screen_field_from_row(row)


def delete_screen_field(record_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> None:
    return delete_catalog_like("issue_screen_fields", record_id, tenant_filter=tenant_filter, current_user=current_user)
