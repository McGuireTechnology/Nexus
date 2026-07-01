from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import census as census_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.persons import ContactPublic, ContactUpdate
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["contacts"])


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
