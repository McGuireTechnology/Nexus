from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import assets as asset_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.assets import (
    AssetAssignmentCreate,
    AssetAssignmentPublic,
    AssetCreate,
    AssetPublic,
    AssetUpdate,
)
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["assets"])


@router.get("/assets", response_model=list[AssetPublic])
def list_assets(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return asset_use_cases.list_assets(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/assets", response_model=AssetPublic, status_code=status.HTTP_201_CREATED)
def create_asset(
    asset: AssetCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return asset_use_cases.create_asset(asset, current_user=current_user)


@router.get("/assets/{asset_id}", response_model=AssetPublic)
def read_asset(
    asset_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.read_asset(
        asset_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/assets/{asset_id}", response_model=AssetPublic)
def update_asset(
    asset_id: str,
    asset: AssetUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.update_asset(
        asset_id,
        asset,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/assets/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(
    asset_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    asset_use_cases.delete_asset(
        asset_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/assets/{asset_id}/archive", response_model=AssetPublic)
def archive_asset(
    asset_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.set_asset_lifecycle(
        asset_id,
        status_value="archived",
        timestamp_column="archived_at",
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/assets/{asset_id}/restore", response_model=AssetPublic)
def restore_asset(
    asset_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.restore_asset(
        asset_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/assets/{asset_id}/retire", response_model=AssetPublic)
def retire_asset(
    asset_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.set_asset_lifecycle(
        asset_id,
        status_value="retired",
        timestamp_column="retired_at",
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/assets/{asset_id}/dispose", response_model=AssetPublic)
def dispose_asset(
    asset_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.set_asset_lifecycle(
        asset_id,
        status_value="disposed",
        timestamp_column="disposed_at",
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/assets/{asset_id}/mark-lost", response_model=AssetPublic)
def mark_asset_lost(
    asset_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.set_asset_lifecycle(
        asset_id,
        status_value="lost",
        timestamp_column="lost_at",
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/assets/{asset_id}/mark-stolen", response_model=AssetPublic)
def mark_asset_stolen(
    asset_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.set_asset_lifecycle(
        asset_id,
        status_value="stolen",
        timestamp_column="stolen_at",
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/assets/{asset_id}/assignments", response_model=list[AssetAssignmentPublic])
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
