from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import census as census_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.persons import CurrentIdentityUpdate, IdentityCreate, IdentityPublic, IdentityUpdate
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Census: Identities"])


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


@router.get("/persons/{person_id}/current-identity", response_model=IdentityPublic, tags=["Census: Persons"])
def read_current_identity(
    person_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.read_current_identity(
        person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/persons/{person_id}/current-identity", response_model=IdentityPublic, tags=["Census: Persons"])
def set_current_identity(
    person_id: str,
    selection: CurrentIdentityUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.set_current_identity(
        person_id,
        selection,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/persons/{person_id}/identities", response_model=list[IdentityPublic], tags=["Census: Persons"])
def list_person_identities(
    person_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.list_person_identities(
        person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/persons/{person_id}/identities",
    response_model=IdentityPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Census: Persons"],
)
def create_person_identity(
    person_id: str,
    identity: IdentityCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return census_use_cases.create_identity(identity, person_id=person_id, current_user=current_user)


@router.get("/persons/{person_id}/identities/{identity_id}", response_model=IdentityPublic, tags=["Census: Persons"])
def read_person_identity(
    person_id: str,
    identity_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.read_identity(
        identity_id,
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/persons/{person_id}/identities/{identity_id}", response_model=IdentityPublic, tags=["Census: Persons"])
def update_person_identity(
    person_id: str,
    identity_id: str,
    identity: IdentityUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.update_identity(
        identity_id,
        identity,
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete(
    "/persons/{person_id}/identities/{identity_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Census: Persons"],
)
def delete_person_identity(
    person_id: str,
    identity_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    census_use_cases.delete_identity(
        identity_id,
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/persons/{person_id}/identities/{identity_id}/activate", response_model=IdentityPublic, tags=["Census: Persons"])
def activate_person_identity(
    person_id: str,
    identity_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.set_identity_active_state(
        identity_id,
        active=True,
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/persons/{person_id}/identities/{identity_id}/deactivate", response_model=IdentityPublic, tags=["Census: Persons"])
def deactivate_person_identity(
    person_id: str,
    identity_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.set_identity_active_state(
        identity_id,
        active=False,
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/persons/{person_id}/identities/{identity_id}/archive", response_model=IdentityPublic, tags=["Census: Persons"])
def archive_person_identity(
    person_id: str,
    identity_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.set_identity_archived(
        identity_id,
        archived=True,
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/persons/{person_id}/identities/{identity_id}/restore", response_model=IdentityPublic, tags=["Census: Persons"])
def restore_person_identity(
    person_id: str,
    identity_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.set_identity_archived(
        identity_id,
        archived=False,
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
