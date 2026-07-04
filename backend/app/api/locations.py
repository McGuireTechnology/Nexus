from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import locations as location_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.locations import (
    LocationCreate,
    LocationPublic,
    LocationTypeCreate,
    LocationTypePublic,
)
from backend.app.domain.users import UserPublic


router = APIRouter()


@router.get("/location-types", response_model=list[LocationTypePublic], tags=["Locations: Location Types"])
def list_location_types(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return location_use_cases.list_location_types(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/location-types",
    response_model=LocationTypePublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Locations: Location Types"],
)
def create_location_type(
    location_type: LocationTypeCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return location_use_cases.create_location_type(location_type, current_user=current_user)


@router.get("/locations", response_model=list[LocationPublic], tags=["Locations: Locations"])
def list_locations(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return location_use_cases.list_locations(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/locations", response_model=LocationPublic, status_code=status.HTTP_201_CREATED, tags=["Locations: Locations"])
def create_location(
    location: LocationCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return location_use_cases.create_location(location, current_user=current_user)
