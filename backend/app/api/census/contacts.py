from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import census as census_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.persons import ContactCreate, ContactOrderUpdate, ContactPublic, ContactUpdate
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Census: Contacts"])


@router.get("/contacts", response_model=list[ContactPublic])
def list_contacts(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return census_use_cases.list_contacts(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/contacts/{contact_id}", response_model=ContactPublic)
def read_contact(
    contact_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.read_contact(
        contact_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/contacts/{contact_id}", response_model=ContactPublic)
def update_contact(
    contact_id: str,
    contact: ContactUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return census_use_cases.update_contact(
        contact_id,
        contact,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(
    contact_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    census_use_cases.delete_contact(
        contact_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/persons/{person_id}/contacts", response_model=list[ContactPublic], tags=["Census: Persons"])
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


@router.post(
    "/persons/{person_id}/contacts",
    response_model=ContactPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Census: Persons"],
)
def create_person_contact(
    person_id: str,
    contact: ContactCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return census_use_cases.create_contact(person_id, contact, current_user=current_user)


@router.put("/persons/{person_id}/contacts/order", response_model=list[ContactPublic], tags=["Census: Persons"])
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


@router.get("/persons/{person_id}/contacts/{contact_id}", response_model=ContactPublic, tags=["Census: Persons"])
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


@router.patch("/persons/{person_id}/contacts/{contact_id}", response_model=ContactPublic, tags=["Census: Persons"])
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


@router.delete(
    "/persons/{person_id}/contacts/{contact_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Census: Persons"],
)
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


@router.get(
    "/persons/{person_id}/identities/{identity_id}/contacts",
    response_model=list[ContactPublic],
    tags=["Census: Persons", "Census: Identities"],
)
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
    tags=["Census: Persons", "Census: Identities"],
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
