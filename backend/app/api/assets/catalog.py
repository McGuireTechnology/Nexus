from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import assets as asset_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.assets import (
    AssetManufacturerCreate,
    AssetManufacturerPublic,
    AssetModelCreate,
    AssetModelPublic,
    AssetModelUpdate,
    AssetTypeCreate,
    AssetTypePublic,
)
from backend.app.domain.users import UserPublic


router = APIRouter()


@router.get("/asset-manufacturers", response_model=list[AssetManufacturerPublic])
def list_asset_manufacturers(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.list_asset_manufacturers(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/asset-manufacturers",
    response_model=AssetManufacturerPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_asset_manufacturer(
    asset_manufacturer: AssetManufacturerCreate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.create_asset_manufacturer(
        asset_manufacturer,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.put("/asset-manufacturers/{manufacturer_id}", response_model=AssetManufacturerPublic)
def update_asset_manufacturer(
    manufacturer_id: str,
    asset_manufacturer: AssetManufacturerCreate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.update_asset_manufacturer(
        manufacturer_id,
        asset_manufacturer,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/asset-manufacturers/{manufacturer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset_manufacturer(
    manufacturer_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    asset_use_cases.delete_asset_manufacturer(
        manufacturer_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/asset-types", response_model=list[AssetTypePublic])
def list_asset_types(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return asset_use_cases.list_asset_types(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/asset-types", response_model=AssetTypePublic, status_code=status.HTTP_201_CREATED)
def create_asset_type(
    asset_type: AssetTypeCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return asset_use_cases.create_asset_type(asset_type, current_user=current_user)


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
