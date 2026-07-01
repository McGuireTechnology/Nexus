from typing import Annotated

from fastapi import APIRouter, Depends, Request

from backend.app.application import census as census_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.persons import IdentityPublic, IdentityUpdate
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["identities"])


@router.get("/identities", response_model=list[IdentityPublic])
def list_identities(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return census_use_cases.list_identities(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/identities/{identity_id}", response_model=IdentityPublic)
def read_identity(
    identity_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.read_identity(
        identity_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/identities/{identity_id}", response_model=IdentityPublic)
def update_identity(
    identity_id: str,
    identity: IdentityUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.update_identity(
        identity_id,
        identity,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
