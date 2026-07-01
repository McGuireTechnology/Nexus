from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import census as census_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.persons import (
    ContactCreate,
    ContactOrderUpdate,
    ContactPublic,
    ContactUpdate,
    CurrentIdentityUpdate,
    IdentityCreate,
    IdentityPublic,
    IdentityUpdate,
    PersonCreate,
    PersonPublic,
    PersonUpdate,
)
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["persons"])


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


@router.get("/persons/{person_id}/current-identity", response_model=IdentityPublic)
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


@router.post("/persons/{person_id}/current-identity", response_model=IdentityPublic)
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


@router.get("/persons/{person_id}/identities", response_model=list[IdentityPublic])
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


@router.post("/persons/{person_id}/identities", response_model=IdentityPublic, status_code=status.HTTP_201_CREATED)
def create_person_identity(
    person_id: str,
    identity: IdentityCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return census_use_cases.create_identity(identity, person_id=person_id, current_user=current_user)


@router.get("/persons/{person_id}/identities/{identity_id}", response_model=IdentityPublic)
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


@router.patch("/persons/{person_id}/identities/{identity_id}", response_model=IdentityPublic)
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


@router.delete("/persons/{person_id}/identities/{identity_id}", status_code=status.HTTP_204_NO_CONTENT)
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


@router.post("/persons/{person_id}/identities/{identity_id}/activate", response_model=IdentityPublic)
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


@router.post("/persons/{person_id}/identities/{identity_id}/deactivate", response_model=IdentityPublic)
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


@router.post("/persons/{person_id}/identities/{identity_id}/archive", response_model=IdentityPublic)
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


@router.post("/persons/{person_id}/identities/{identity_id}/restore", response_model=IdentityPublic)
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


@router.get("/persons/{person_id}/contacts", response_model=list[ContactPublic])
def list_person_contacts(
    person_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.list_person_contacts(
        person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/persons/{person_id}/contacts", response_model=ContactPublic, status_code=status.HTTP_201_CREATED)
def create_person_contact(
    person_id: str,
    contact: ContactCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return census_use_cases.create_contact(person_id, contact, current_user=current_user)


@router.put("/persons/{person_id}/contacts/order", response_model=list[ContactPublic])
def update_person_contact_order(
    person_id: str,
    order: ContactOrderUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.update_person_contact_order(
        person_id,
        order,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/persons/{person_id}/contacts/{contact_id}", response_model=ContactPublic)
def read_person_contact(
    person_id: str,
    contact_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.read_contact(
        contact_id,
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/persons/{person_id}/contacts/{contact_id}", response_model=ContactPublic)
def update_person_contact(
    person_id: str,
    contact_id: str,
    contact: ContactUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.update_contact(
        contact_id,
        contact,
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/persons/{person_id}/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person_contact(
    person_id: str,
    contact_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    census_use_cases.delete_contact(
        contact_id,
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/persons/{person_id}/identities/{identity_id}/contacts", response_model=list[ContactPublic])
def list_identity_contacts(
    person_id: str,
    identity_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.list_person_contacts(
        person_id,
        identity_id=identity_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/persons/{person_id}/identities/{identity_id}/contacts",
    response_model=ContactPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_identity_contact(
    person_id: str,
    identity_id: str,
    contact: ContactCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return census_use_cases.create_contact(
        person_id,
        contact,
        identity_id=identity_id,
        current_user=current_user,
    )
