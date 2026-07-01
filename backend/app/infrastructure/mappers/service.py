from collections.abc import Mapping
from typing import Any

from backend.app.domain.service import (
    IssueAttachmentPublic,
    IssueCatalogPublic,
    IssueCommentPublic,
    IssueHistoryPublic,
    IssueLinkPublic,
    IssuePublic,
    IssueScreenFieldPublic,
    IssueWatcherPublic,
    IssueWorkflowStatusPublic,
    IssueWorkflowTransitionPublic,
)


def issue_from_row(row: Mapping[str, Any]) -> IssuePublic:
    return IssuePublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        project_id=str(row["project_id"]) if row["project_id"] else None,
        issue_type=row["issue_type"],
        title=row["title"],
        description=row["description"],
        status=row["status"],
        priority=row["priority"],
        opened_at=row["opened_at"],
        closed_at=row["closed_at"],
        archived_at=row.get("archived_at"),
        created_at=row["created_at"],
    )


def issue_comment_from_row(row: Mapping[str, Any]) -> IssueCommentPublic:
    return IssueCommentPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        issue_id=str(row["issue_id"]),
        user_id=str(row["user_id"]) if row["user_id"] else None,
        body=row["body"],
        created_at=row["created_at"],
    )


def issue_attachment_from_row(row: Mapping[str, Any]) -> IssueAttachmentPublic:
    return IssueAttachmentPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        issue_id=str(row["issue_id"]),
        file_name=row["file_name"],
        url=row["url"],
        content_type=row["content_type"],
        created_at=row["created_at"],
    )


def issue_link_from_row(row: Mapping[str, Any]) -> IssueLinkPublic:
    return IssueLinkPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        issue_id=str(row["issue_id"]),
        linked_issue_id=str(row["linked_issue_id"]),
        link_type_id=str(row["link_type_id"]) if row["link_type_id"] else None,
        created_at=row["created_at"],
    )


def issue_history_from_row(row: Mapping[str, Any]) -> IssueHistoryPublic:
    return IssueHistoryPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        issue_id=str(row["issue_id"]),
        event_type=row["event_type"],
        details=row["details"],
        created_at=row["created_at"],
    )


def issue_watcher_from_row(row: Mapping[str, Any]) -> IssueWatcherPublic:
    return IssueWatcherPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        issue_id=str(row["issue_id"]),
        user_id=str(row["user_id"]),
        created_at=row["created_at"],
    )


def issue_catalog_from_row(row: Mapping[str, Any]) -> IssueCatalogPublic:
    return IssueCatalogPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        description=row["description"],
        created_at=row["created_at"],
    )


def issue_workflow_status_from_row(row: Mapping[str, Any]) -> IssueWorkflowStatusPublic:
    return IssueWorkflowStatusPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        workflow_id=str(row["workflow_id"]),
        status_id=str(row["status_id"]),
        created_at=row["created_at"],
    )


def issue_workflow_transition_from_row(
    row: Mapping[str, Any],
) -> IssueWorkflowTransitionPublic:
    return IssueWorkflowTransitionPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        workflow_id=str(row["workflow_id"]),
        from_status_id=str(row["from_status_id"]) if row["from_status_id"] else None,
        to_status_id=str(row["to_status_id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def issue_screen_field_from_row(row: Mapping[str, Any]) -> IssueScreenFieldPublic:
    return IssueScreenFieldPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        screen_id=str(row["screen_id"]),
        field_id=str(row["field_id"]),
        sort_order=row["sort_order"],
        created_at=row["created_at"],
    )
