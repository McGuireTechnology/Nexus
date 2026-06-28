from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import assets as asset_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.assets import AssetCreate, AssetPublic, AssetUpdate
from backend.app.domain.users import UserPublic


router = APIRouter()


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


@router.put("/assets/{asset_id}", response_model=AssetPublic)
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
