from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import assets as asset_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.assets import AssetAssignmentCreate, AssetAssignmentPublic
from backend.app.domain.users import UserPublic


router = APIRouter()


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
