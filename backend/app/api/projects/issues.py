from typing import Annotated

from fastapi import APIRouter, Depends, Path, Request, Response, status

from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.application import projects as project_use_cases
from backend.app.application import service as service_use_cases
from backend.app.domain.service import (
    IssueAttachmentCreate,
    IssueAttachmentPublic,
    IssueCatalogCreate,
    IssueCatalogPublic,
    IssueCatalogUpdate,
    IssueCommentCreate,
    IssueCommentPublic,
    IssueCreate,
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


router = APIRouter()


@router.get("/issues", response_model=list[IssuePublic], tags=["Projects: Issues"])
def list_issues(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.list_issues(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/issues", response_model=IssuePublic, status_code=status.HTTP_201_CREATED, tags=["Projects: Issues"])
def create_issue(
    issue: IssueCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return service_use_cases.create_issue(issue, current_user=current_user)


@router.get("/issues/{issue_id}", response_model=IssuePublic, tags=["Projects: Issues"])
def read_issue(issue_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.read_issue(
        issue_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/issues/{issue_id}", response_model=IssuePublic, tags=["Projects: Issues"])
def update_issue(
    issue_id: str,
    issue: IssueUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return service_use_cases.update_issue(
        issue_id,
        issue,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/issues/{issue_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Projects: Issues"])
def delete_issue(issue_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    service_use_cases.delete_issue(
        issue_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/issues/{issue_id}/archive", response_model=IssuePublic, tags=["Projects: Issues"])
def archive_issue(issue_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.set_issue_archived(
        issue_id,
        archived=True,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/issues/{issue_id}/restore", response_model=IssuePublic, tags=["Projects: Issues"])
def restore_issue(issue_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.set_issue_archived(
        issue_id,
        archived=False,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/projects/{project_id}/issues", response_model=list[IssuePublic], tags=["Projects: Projects", "Projects: Issues"])
def list_project_issues(
    project_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return project_use_cases.list_project_issues(
        project_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/projects/{project_id}/issues",
    response_model=IssuePublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Projects: Projects", "Projects: Issues"],
)
def create_project_issue(
    project_id: str,
    issue: IssueCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return project_use_cases.create_project_issue(
        project_id,
        issue,
        current_user=current_user,
    )


@router.get(
    "/issues/{issue_id}/transitions",
    response_model=list[IssueWorkflowTransitionPublic],
    tags=["Projects: Issues", "Projects: Issue Workflow Transitions"],
)
def list_issue_transitions(
    issue_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return service_use_cases.list_issue_transitions(
        issue_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/issues/{issue_id}/transition",
    response_model=IssuePublic,
    tags=["Projects: Issues", "Projects: Issue Workflow Transitions"],
)
def transition_issue(
    issue_id: str,
    transition: IssueTransitionCreate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return service_use_cases.transition_issue(
        issue_id,
        transition,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/issues/{issue_id}/comments", response_model=list[IssueCommentPublic], tags=["Projects: Issues", "Projects: Issue Comments"])
def list_issue_comments(issue_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.list_issue_comments(issue_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.post(
    "/issues/{issue_id}/comments",
    response_model=IssueCommentPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Projects: Issues", "Projects: Issue Comments"],
)
def create_issue_comment(issue_id: str, comment: IssueCommentCreate, current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)]):
    return service_use_cases.create_issue_comment(issue_id, comment, current_user=current_user)


@router.get(
    "/issues/{issue_id}/attachments",
    response_model=list[IssueAttachmentPublic],
    tags=["Projects: Issues", "Projects: Issue Attachments"],
)
def list_issue_attachments(issue_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.list_issue_attachments(issue_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.post(
    "/issues/{issue_id}/attachments",
    response_model=IssueAttachmentPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Projects: Issues", "Projects: Issue Attachments"],
)
def create_issue_attachment(issue_id: str, attachment: IssueAttachmentCreate, current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)]):
    return service_use_cases.create_issue_attachment(issue_id, attachment, current_user=current_user)


@router.get("/issues/{issue_id}/links", response_model=list[IssueLinkPublic], tags=["Projects: Issues", "Projects: Issue Links"])
def list_issue_links(issue_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.list_issue_links(issue_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.post(
    "/issues/{issue_id}/links",
    response_model=IssueLinkPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Projects: Issues", "Projects: Issue Links"],
)
def create_issue_link(issue_id: str, link: IssueLinkCreate, current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)]):
    return service_use_cases.create_issue_link(issue_id, link, current_user=current_user)


@router.get("/issues/{issue_id}/history", response_model=list[IssueHistoryPublic], tags=["Projects: Issues", "Projects: Issue History"])
def list_issue_history(issue_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.list_issue_history(issue_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.get("/issues/{issue_id}/activity", response_model=list[IssueHistoryPublic], tags=["Projects: Issues", "Projects: Issue History"])
def list_issue_activity(issue_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.list_issue_activity(issue_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.get("/issues/{issue_id}/watchers", response_model=list[IssueWatcherPublic], tags=["Projects: Issues", "Projects: Issue Watchers"])
def list_issue_watchers(issue_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.list_issue_watchers(issue_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.post(
    "/issues/{issue_id}/watchers",
    response_model=IssueWatcherPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Projects: Issues", "Projects: Issue Watchers"],
)
def create_issue_watcher(issue_id: str, watcher: IssueWatcherCreate, current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)]):
    return service_use_cases.create_issue_watcher(issue_id, watcher, current_user=current_user)


@router.delete(
    "/issues/{issue_id}/watchers/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Projects: Issues", "Projects: Issue Watchers"],
)
def delete_issue_watcher(issue_id: str, user_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    service_use_cases.delete_issue_watcher(issue_id, user_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def _add_catalog_routes(path: str, table: str, param_name: str, tag: str):
    def list_records(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
        return service_use_cases.list_catalog(table, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)

    def create_record(payload: IssueCatalogCreate, current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)]):
        return service_use_cases.create_catalog(table, payload, current_user=current_user)

    def read_record(
        record_id: str = Path(alias=param_name),
        request: Request = None,
        current_user: Annotated[UserPublic, Depends(get_current_user)] = None,
    ):
        return service_use_cases.read_catalog(table, record_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)

    def update_record(
        payload: IssueCatalogUpdate,
        record_id: str = Path(alias=param_name),
        request: Request = None,
        current_user: Annotated[UserPublic, Depends(get_current_user)] = None,
    ):
        return service_use_cases.update_catalog(table, record_id, payload, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)

    def delete_record(
        record_id: str = Path(alias=param_name),
        request: Request = None,
        current_user: Annotated[UserPublic, Depends(get_current_user)] = None,
    ):
        service_use_cases.delete_catalog(table, record_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    router.add_api_route(path, list_records, methods=["GET"], response_model=list[IssueCatalogPublic], tags=[tag])
    router.add_api_route(
        path,
        create_record,
        methods=["POST"],
        response_model=IssueCatalogPublic,
        status_code=status.HTTP_201_CREATED,
        tags=[tag],
    )
    router.add_api_route(f"{path}/{{{param_name}}}", read_record, methods=["GET"], response_model=IssueCatalogPublic, tags=[tag])
    router.add_api_route(f"{path}/{{{param_name}}}", update_record, methods=["PATCH"], response_model=IssueCatalogPublic, tags=[tag])
    router.add_api_route(f"{path}/{{{param_name}}}", delete_record, methods=["DELETE"], status_code=status.HTTP_204_NO_CONTENT, tags=[tag])


for route_path, table_name, route_param, route_tag in (
    ("/issue-types", "issue_types", "issue_type_id", "Projects: Issue Types"),
    ("/issue-statuses", "issue_statuses", "issue_status_id", "Projects: Issue Statuses"),
    ("/issue-priorities", "issue_priorities", "issue_priority_id", "Projects: Issue Priorities"),
    ("/issue-workflows", "issue_workflows", "issue_workflow_id", "Projects: Issue Workflows"),
    ("/issue-link-types", "issue_link_types", "issue_link_type_id", "Projects: Issue Link Types"),
    ("/issue-fields", "issue_fields", "issue_field_id", "Projects: Issue Fields"),
    ("/issue-screens", "issue_screens", "issue_screen_id", "Projects: Issue Screens"),
):
    _add_catalog_routes(route_path, table_name, route_param, route_tag)


@router.get("/issue-workflow-statuses", response_model=list[IssueWorkflowStatusPublic], tags=["Projects: Issue Workflow Statuses"])
def list_workflow_statuses(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.list_workflow_statuses(tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.post(
    "/issue-workflow-statuses",
    response_model=IssueWorkflowStatusPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Projects: Issue Workflow Statuses"],
)
def create_workflow_status(payload: IssueWorkflowStatusCreate, current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)]):
    return service_use_cases.create_workflow_status(payload, current_user=current_user)


@router.get(
    "/issue-workflow-statuses/{issue_workflow_status_id}",
    response_model=IssueWorkflowStatusPublic,
    tags=["Projects: Issue Workflow Statuses"],
)
def read_workflow_status(issue_workflow_status_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.read_workflow_status(issue_workflow_status_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.patch(
    "/issue-workflow-statuses/{issue_workflow_status_id}",
    response_model=IssueWorkflowStatusPublic,
    tags=["Projects: Issue Workflow Statuses"],
)
def update_workflow_status(issue_workflow_status_id: str, payload: IssueWorkflowStatusUpdate, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.update_workflow_status(issue_workflow_status_id, payload, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.delete(
    "/issue-workflow-statuses/{issue_workflow_status_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Projects: Issue Workflow Statuses"],
)
def delete_workflow_status(issue_workflow_status_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    service_use_cases.delete_workflow_status(issue_workflow_status_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/issue-workflow-transitions", response_model=list[IssueWorkflowTransitionPublic], tags=["Projects: Issue Workflow Transitions"])
def list_workflow_transitions(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.list_workflow_transitions(tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.post(
    "/issue-workflow-transitions",
    response_model=IssueWorkflowTransitionPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Projects: Issue Workflow Transitions"],
)
def create_workflow_transition(payload: IssueWorkflowTransitionCreate, current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)]):
    return service_use_cases.create_workflow_transition(payload, current_user=current_user)


@router.get(
    "/issue-workflow-transitions/{issue_workflow_transition_id}",
    response_model=IssueWorkflowTransitionPublic,
    tags=["Projects: Issue Workflow Transitions"],
)
def read_workflow_transition(issue_workflow_transition_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.read_workflow_transition(issue_workflow_transition_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.patch(
    "/issue-workflow-transitions/{issue_workflow_transition_id}",
    response_model=IssueWorkflowTransitionPublic,
    tags=["Projects: Issue Workflow Transitions"],
)
def update_workflow_transition(issue_workflow_transition_id: str, payload: IssueWorkflowTransitionUpdate, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.update_workflow_transition(issue_workflow_transition_id, payload, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.delete(
    "/issue-workflow-transitions/{issue_workflow_transition_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Projects: Issue Workflow Transitions"],
)
def delete_workflow_transition(issue_workflow_transition_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    service_use_cases.delete_workflow_transition(issue_workflow_transition_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/issue-screen-fields", response_model=list[IssueScreenFieldPublic], tags=["Projects: Issue Screen Fields"])
def list_screen_fields(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.list_screen_fields(tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.post(
    "/issue-screen-fields",
    response_model=IssueScreenFieldPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Projects: Issue Screen Fields"],
)
def create_screen_field(payload: IssueScreenFieldCreate, current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)]):
    return service_use_cases.create_screen_field(payload, current_user=current_user)


@router.get(
    "/issue-screen-fields/{issue_screen_field_id}",
    response_model=IssueScreenFieldPublic,
    tags=["Projects: Issue Screen Fields"],
)
def read_screen_field(issue_screen_field_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.read_screen_field(issue_screen_field_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.patch(
    "/issue-screen-fields/{issue_screen_field_id}",
    response_model=IssueScreenFieldPublic,
    tags=["Projects: Issue Screen Fields"],
)
def update_screen_field(issue_screen_field_id: str, payload: IssueScreenFieldUpdate, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return service_use_cases.update_screen_field(issue_screen_field_id, payload, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)


@router.delete(
    "/issue-screen-fields/{issue_screen_field_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Projects: Issue Screen Fields"],
)
def delete_screen_field(issue_screen_field_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    service_use_cases.delete_screen_field(issue_screen_field_id, tenant_filter=request.headers.get("X-Tenant-Filter", ""), current_user=current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
