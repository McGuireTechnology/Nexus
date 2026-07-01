from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import configuration as configuration_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.configuration import (
    ConfigurationItemCreate,
    ConfigurationItemPublic,
    ConfigurationItemUpdate,
    ConfigurationRelationshipCreate,
    ConfigurationRelationshipPublic,
)
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["configuration-items"])


@router.get("/configuration-items", response_model=list[ConfigurationItemPublic])
def list_configuration_items(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return configuration_use_cases.list_configuration_items(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/configuration-items",
    response_model=ConfigurationItemPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_configuration_item(
    item: ConfigurationItemCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return configuration_use_cases.create_configuration_item(
        item,
        current_user=current_user,
    )


@router.get("/configuration-items/{ci_id}", response_model=ConfigurationItemPublic)
def read_configuration_item(
    ci_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return configuration_use_cases.read_configuration_item(
        ci_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/configuration-items/{ci_id}", response_model=ConfigurationItemPublic)
def update_configuration_item(
    ci_id: str,
    item: ConfigurationItemUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return configuration_use_cases.update_configuration_item(
        ci_id,
        item,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/configuration-items/{ci_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_configuration_item(
    ci_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    configuration_use_cases.delete_configuration_item(
        ci_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/configuration-items/{ci_id}/archive", response_model=ConfigurationItemPublic)
def archive_configuration_item(
    ci_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return configuration_use_cases.archive_configuration_item(
        ci_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/configuration-items/{ci_id}/restore", response_model=ConfigurationItemPublic)
def restore_configuration_item(
    ci_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return configuration_use_cases.restore_configuration_item(
        ci_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get(
    "/configuration-items/{ci_id}/relationships",
    response_model=list[ConfigurationRelationshipPublic],
)
def list_relationships_for_configuration_item(
    ci_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return configuration_use_cases.list_relationships_for_configuration_item(
        ci_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/configuration-items/{ci_id}/relationships",
    response_model=ConfigurationRelationshipPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_configuration_relationship(
    ci_id: str,
    relationship: ConfigurationRelationshipCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return configuration_use_cases.create_configuration_relationship(
        ci_id,
        relationship,
        current_user=current_user,
    )


@router.delete("/relationships/{relationship_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_configuration_relationship(
    relationship_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    configuration_use_cases.delete_configuration_relationship(
        relationship_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
