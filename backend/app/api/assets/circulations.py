from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import assets as asset_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.assets import AssetCirculationCreate, AssetCirculationPublic
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Assets: Circulations"])


@router.get("/asset-circulations", response_model=list[AssetCirculationPublic])
def list_asset_circulations(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return asset_use_cases.list_asset_circulations(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/asset-circulations",
    response_model=AssetCirculationPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_asset_circulation(
    circulation: AssetCirculationCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return asset_use_cases.create_asset_circulation(circulation, current_user=current_user)
