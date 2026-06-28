from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import users as user_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.users import (
    UserGroupCreate,
    UserGroupMembershipCreate,
    UserGroupMembershipPublic,
    UserGroupPublic,
    UserPublic,
)


router = APIRouter()


@router.get("/users", response_model=list[UserPublic])
def list_users(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return user_use_cases.list_users(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/user-groups", response_model=list[UserGroupPublic])
def list_user_groups(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return user_use_cases.list_user_groups(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/user-groups", response_model=UserGroupPublic, status_code=status.HTTP_201_CREATED)
def create_user_group(
    user_group: UserGroupCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return user_use_cases.create_user_group(user_group, current_user=current_user)


@router.get("/user-group-memberships", response_model=list[UserGroupMembershipPublic])
def list_user_group_memberships(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.list_user_group_memberships(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/user-group-memberships",
    response_model=UserGroupMembershipPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_user_group_membership(
    user_group_membership: UserGroupMembershipCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return user_use_cases.create_user_group_membership(
        user_group_membership,
        current_user=current_user,
    )
