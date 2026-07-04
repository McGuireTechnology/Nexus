from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import assets as asset_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.assets import AssetRepairCreate, AssetRepairPublic
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Assets: Repairs"])


@router.get("/asset-repairs", response_model=list[AssetRepairPublic])
def list_asset_repairs(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return asset_use_cases.list_asset_repairs(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/asset-repairs", response_model=AssetRepairPublic, status_code=status.HTTP_201_CREATED)
def create_asset_repair(
    repair: AssetRepairCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return asset_use_cases.create_asset_repair(repair, current_user=current_user)
