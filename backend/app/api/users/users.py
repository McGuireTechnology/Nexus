from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import users as user_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.users import (
    UserCreate,
    GroupPublic,
    UserPublic,
    UserUpdate,
)


router = APIRouter(tags=["users"])


@router.get("/users", response_model=list[UserPublic])
def list_users(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return user_use_cases.list_users(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/users", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def create_user(
    user: UserCreate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return user_use_cases.create_user(
        user,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/users/{user_id}", response_model=UserPublic)
def read_user(
    user_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.read_user(
        user_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/users/{user_id}", response_model=UserPublic)
def update_user(
    user_id: str,
    user: UserUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.update_user(
        user_id,
        user,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    user_use_cases.delete_user(
        user_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/users/{user_id}/deactivate", response_model=UserPublic)
def deactivate_user(
    user_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.deactivate_user(
        user_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/users/{user_id}/restore", response_model=UserPublic)
def restore_user(
    user_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return user_use_cases.restore_user(
        user_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/users/{user_id}/groups", response_model=list[GroupPublic])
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
