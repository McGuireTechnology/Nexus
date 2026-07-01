from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import projects as project_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.projects import ProjectCreate, ProjectPublic, ProjectUpdate
from backend.app.domain.service import IssueCreate, IssuePublic
from backend.app.domain.users import GroupPublic, UserPublic


router = APIRouter(tags=["projects"])


@router.get("/projects", response_model=list[ProjectPublic])
def list_projects(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return project_use_cases.list_projects(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/projects", response_model=ProjectPublic, status_code=status.HTTP_201_CREATED)
def create_project(
    project: ProjectCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return project_use_cases.create_project(project, current_user=current_user)


@router.get("/projects/{project_id}", response_model=ProjectPublic)
def read_project(project_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return project_use_cases.read_project(
        project_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/projects/{project_id}", response_model=ProjectPublic)
def update_project(
    project_id: str,
    project: ProjectUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return project_use_cases.update_project(
        project_id,
        project,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    project_use_cases.delete_project(
        project_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/projects/{project_id}/archive", response_model=ProjectPublic)
def archive_project(project_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return project_use_cases.set_project_archived(
        project_id,
        archived=True,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/projects/{project_id}/restore", response_model=ProjectPublic)
def restore_project(project_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return project_use_cases.set_project_archived(
        project_id,
        archived=False,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/projects/{project_id}/issues", response_model=list[IssuePublic])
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


@router.post("/projects/{project_id}/issues", response_model=IssuePublic, status_code=status.HTTP_201_CREATED)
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


@router.get("/projects/{project_id}/groups", response_model=list[GroupPublic])
def list_project_groups(
    project_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return project_use_cases.list_project_groups(
        project_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
