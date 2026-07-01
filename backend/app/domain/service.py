from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


IssueType = Literal[
    "known_problem",
    "service_request",
    "change",
    "post_incident_analysis",
    "incident",
    "repair",
]
IssueStatus = Literal["open", "in_progress", "resolved", "cancelled"]
IssuePriority = Literal["low", "normal", "high", "critical"]
IssueCreateType = Literal[
    "known_problem",
    "service_request",
    "change",
    "post_incident_analysis",
    "incident",
]


class IssueCreate(BaseModel):
    project_id: str | None = Field(default=None, max_length=26)
    issue_type: str = Field(default="service_request", min_length=1, max_length=80)
    title: str = Field(min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    status: str = Field(default="open", min_length=1, max_length=80)
    priority: str = Field(default="normal", min_length=1, max_length=80)
    opened_at: datetime | None = None
    closed_at: datetime | None = None


class IssueUpdate(BaseModel):
    project_id: str | None = Field(default=None, max_length=26)
    issue_type: str | None = Field(default=None, min_length=1, max_length=80)
    title: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    status: str | None = Field(default=None, min_length=1, max_length=80)
    priority: str | None = Field(default=None, min_length=1, max_length=80)
    opened_at: datetime | None = None
    closed_at: datetime | None = None


class IssueTransitionCreate(BaseModel):
    transition_id: str | None = Field(default=None, max_length=26)
    status: str | None = Field(default=None, min_length=1, max_length=80)


class IssuePublic(BaseModel):
    id: str
    tenant_id: str
    project_id: str | None = None
    issue_type: str
    title: str
    description: str | None = None
    status: str
    priority: str
    opened_at: datetime
    closed_at: datetime | None = None
    archived_at: datetime | None = None
    created_at: datetime


class IssueCommentCreate(BaseModel):
    body: str = Field(min_length=1, max_length=4000)


class IssueCommentPublic(BaseModel):
    id: str
    tenant_id: str
    issue_id: str
    user_id: str | None = None
    body: str
    created_at: datetime


class IssueAttachmentCreate(BaseModel):
    file_name: str = Field(min_length=1, max_length=255)
    url: str | None = Field(default=None, max_length=2000)
    content_type: str | None = Field(default=None, max_length=120)


class IssueAttachmentPublic(BaseModel):
    id: str
    tenant_id: str
    issue_id: str
    file_name: str
    url: str | None = None
    content_type: str | None = None
    created_at: datetime


class IssueLinkCreate(BaseModel):
    linked_issue_id: str = Field(min_length=26, max_length=26)
    link_type_id: str | None = Field(default=None, max_length=26)


class IssueLinkPublic(BaseModel):
    id: str
    tenant_id: str
    issue_id: str
    linked_issue_id: str
    link_type_id: str | None = None
    created_at: datetime


class IssueHistoryPublic(BaseModel):
    id: str
    tenant_id: str
    issue_id: str
    event_type: str
    details: str | None = None
    created_at: datetime


class IssueWatcherCreate(BaseModel):
    user_id: str = Field(min_length=26, max_length=26)


class IssueWatcherPublic(BaseModel):
    id: str
    tenant_id: str
    issue_id: str
    user_id: str
    created_at: datetime


class IssueCatalogCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)


class IssueCatalogUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)


class IssueCatalogPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    description: str | None = None
    created_at: datetime


class IssueWorkflowStatusCreate(BaseModel):
    workflow_id: str = Field(min_length=26, max_length=26)
    status_id: str = Field(min_length=26, max_length=26)


class IssueWorkflowStatusUpdate(BaseModel):
    workflow_id: str | None = Field(default=None, min_length=26, max_length=26)
    status_id: str | None = Field(default=None, min_length=26, max_length=26)


class IssueWorkflowStatusPublic(BaseModel):
    id: str
    tenant_id: str
    workflow_id: str
    status_id: str
    created_at: datetime


class IssueWorkflowTransitionCreate(BaseModel):
    workflow_id: str = Field(min_length=26, max_length=26)
    from_status_id: str | None = Field(default=None, max_length=26)
    to_status_id: str = Field(min_length=26, max_length=26)
    name: str = Field(min_length=1, max_length=120)


class IssueWorkflowTransitionUpdate(BaseModel):
    workflow_id: str | None = Field(default=None, min_length=26, max_length=26)
    from_status_id: str | None = Field(default=None, max_length=26)
    to_status_id: str | None = Field(default=None, min_length=26, max_length=26)
    name: str | None = Field(default=None, min_length=1, max_length=120)


class IssueWorkflowTransitionPublic(BaseModel):
    id: str
    tenant_id: str
    workflow_id: str
    from_status_id: str | None = None
    to_status_id: str
    name: str
    created_at: datetime


class IssueScreenFieldCreate(BaseModel):
    screen_id: str = Field(min_length=26, max_length=26)
    field_id: str = Field(min_length=26, max_length=26)
    sort_order: int = 0


class IssueScreenFieldUpdate(BaseModel):
    screen_id: str | None = Field(default=None, min_length=26, max_length=26)
    field_id: str | None = Field(default=None, min_length=26, max_length=26)
    sort_order: int | None = None


class IssueScreenFieldPublic(BaseModel):
    id: str
    tenant_id: str
    screen_id: str
    field_id: str
    sort_order: int
    created_at: datetime


__all__ = [
    "IssueAttachmentCreate",
    "IssueAttachmentPublic",
    "IssueCatalogCreate",
    "IssueCatalogPublic",
    "IssueCatalogUpdate",
    "IssueCommentCreate",
    "IssueCommentPublic",
    "IssueCreate",
    "IssueCreateType",
    "IssueHistoryPublic",
    "IssueLinkCreate",
    "IssueLinkPublic",
    "IssuePriority",
    "IssuePublic",
    "IssueScreenFieldCreate",
    "IssueScreenFieldPublic",
    "IssueScreenFieldUpdate",
    "IssueStatus",
    "IssueTransitionCreate",
    "IssueType",
    "IssueUpdate",
    "IssueWatcherCreate",
    "IssueWatcherPublic",
    "IssueWorkflowStatusCreate",
    "IssueWorkflowStatusPublic",
    "IssueWorkflowStatusUpdate",
    "IssueWorkflowTransitionCreate",
    "IssueWorkflowTransitionPublic",
    "IssueWorkflowTransitionUpdate",
]
