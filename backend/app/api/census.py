from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import census as census_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.persons import (
    IdentityCreate,
    IdentityPublic,
    PersonCreate,
    PersonPublic,
)
from backend.app.domain.users import UserPublic


router = APIRouter()


@router.get("/persons", response_model=list[PersonPublic])
def list_persons(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return census_use_cases.list_persons(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/persons", response_model=PersonPublic, status_code=status.HTTP_201_CREATED)
def create_person(
    person: PersonCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return census_use_cases.create_person(person, current_user=current_user)


@router.get("/identities", response_model=list[IdentityPublic])
def list_identities(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return census_use_cases.list_identities(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/identities", response_model=IdentityPublic, status_code=status.HTTP_201_CREATED)
def create_identity(
    identity: IdentityCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return census_use_cases.create_identity(identity, current_user=current_user)
