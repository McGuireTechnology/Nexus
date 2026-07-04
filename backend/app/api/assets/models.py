from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import assets as asset_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.assets import AssetModelCreate, AssetModelPublic, AssetModelUpdate
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Assets: Models"])


@router.get("/asset-models", response_model=list[AssetModelPublic])
def list_asset_models(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return asset_use_cases.list_asset_models(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/asset-models", response_model=AssetModelPublic, status_code=status.HTTP_201_CREATED)
def create_asset_model(
    asset_model: AssetModelCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return asset_use_cases.create_asset_model(asset_model, current_user=current_user)


@router.put("/asset-models/{model_id}", response_model=AssetModelPublic)
def update_asset_model(
    model_id: str,
    asset_model: AssetModelUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.update_asset_model(
        model_id,
        asset_model,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
