from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import census as census_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.persons import (
    PersonCreate,
    PersonPublic,
    PersonUpdate,
)
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Census: Persons"])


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


@router.get("/persons/{person_id}", response_model=PersonPublic)
def read_person(person_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return census_use_cases.read_person(
        person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/persons/{person_id}", response_model=PersonPublic)
def update_person(
    person_id: str,
    person: PersonUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.update_person(
        person_id,
        person,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/persons/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(person_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    census_use_cases.delete_person(
        person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/persons/{person_id}/archive", response_model=PersonPublic)
def archive_person(person_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return census_use_cases.set_person_archived(
        person_id,
        archived=True,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/persons/{person_id}/restore", response_model=PersonPublic)
def restore_person(person_id: str, request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return census_use_cases.set_person_archived(
        person_id,
        archived=False,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
