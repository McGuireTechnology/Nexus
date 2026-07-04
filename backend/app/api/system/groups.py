from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import projects as project_use_cases
from backend.app.application import tenants as tenant_use_cases
from backend.app.application import users as user_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.users import (
    GroupCreate,
    GroupMembershipCreate,
    GroupMembershipPublic,
    GroupPublic,
    GroupUpdate,
    UserPublic,
)


router = APIRouter(tags=["System: Groups"])


@router.get("/groups", response_model=list[GroupPublic])
def list_groups(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.list_groups(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/groups", response_model=GroupPublic, status_code=status.HTTP_201_CREATED)
def create_group(
    group: GroupCreate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return user_use_cases.create_group(
        group,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/groups/{group_id}", response_model=GroupPublic)
def read_group(
    group_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.read_group(
        group_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/groups/{group_id}", response_model=GroupPublic)
def update_group(
    group_id: str,
    group: GroupUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.update_group(
        group_id,
        group,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/groups/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(
    group_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    user_use_cases.delete_group(
        group_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/groups/{group_id}/archive", response_model=GroupPublic)
def archive_group(
    group_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.archive_group(
        group_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/groups/{group_id}/restore", response_model=GroupPublic)
def restore_group(
    group_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.restore_group(
        group_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/groups/{group_id}/memberships", response_model=list[GroupMembershipPublic], tags=["System: Group Memberships"])
def list_memberships_for_group(
    group_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.list_memberships_for_group(
        group_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/groups/{group_id}/memberships",
    response_model=GroupMembershipPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["System: Group Memberships"],
)
def add_membership_to_group(
    group_id: str,
    membership: GroupMembershipCreate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.add_membership_to_group(
        group_id,
        membership,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete(
    "/groups/{group_id}/memberships/{membership_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["System: Group Memberships"],
)
def remove_membership_from_group(
    group_id: str,
    membership_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    user_use_cases.remove_membership_from_group(
        group_id,
        membership_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/projects/{project_id}/groups", response_model=list[GroupPublic], tags=["Projects: Projects"])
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


@router.get("/tenants/{tenant_id}/groups", response_model=list[GroupPublic], tags=["System: Tenants"])
def list_tenant_groups(
    tenant_id: str,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.list_tenant_groups(tenant_id, current_user=current_user)


@router.get("/users/{user_id}/groups", response_model=list[GroupPublic], tags=["System: Users"])
def list_groups_for_user(
    user_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.list_groups_for_user(
        user_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/me/groups", response_model=list[GroupPublic], tags=["System: Me"])
def list_current_user_groups(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.list_current_user_groups(current_user=current_user)
