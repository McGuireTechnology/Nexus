from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import assets as asset_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.assets import (
    AssetAssignmentCreate,
    AssetAssignmentPublic,
    AssetAssignmentUpdate,
)
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Assets: Assignments"])


@router.get("/asset-assignments", response_model=list[AssetAssignmentPublic])
def list_asset_assignments(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.list_asset_assignments(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/asset-assignments",
    response_model=AssetAssignmentPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_asset_assignment(
    assignment: AssetAssignmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return asset_use_cases.create_asset_assignment(assignment, current_user=current_user)


@router.get("/assignments/{assignment_id}", response_model=AssetAssignmentPublic)
def read_assignment(
    assignment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.read_assignment(
        assignment_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/assignments/{assignment_id}", response_model=AssetAssignmentPublic)
def update_assignment(
    assignment_id: str,
    assignment: AssetAssignmentUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.update_assignment(
        assignment_id,
        assignment,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/assignments/{assignment_id}/close", response_model=AssetAssignmentPublic)
def close_assignment(
    assignment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.close_assignment(
        assignment_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/assets/{asset_id}/assignments", response_model=list[AssetAssignmentPublic], tags=["Assets: Assets"])
def list_assignments_for_asset(
    asset_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.list_assignments_for_asset(
        asset_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/assets/{asset_id}/assignments",
    response_model=AssetAssignmentPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Assets: Assets"],
)
def create_assignment_for_asset(
    asset_id: str,
    assignment: AssetAssignmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return asset_use_cases.create_assignment_for_asset(
        asset_id,
        assignment,
        current_user=current_user,
    )
