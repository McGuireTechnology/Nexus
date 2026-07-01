from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import tenants as tenant_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.tenants import (
    TenantCreate,
    TenantPublic,
    TenantUpdate,
)
from backend.app.domain.users import GroupPublic, UserPublic


router = APIRouter(tags=["tenants"])


@router.get("/tenants", response_model=list[TenantPublic])
def list_tenants(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return tenant_use_cases.list_tenants(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/tenants", response_model=TenantPublic, status_code=status.HTTP_201_CREATED)
def create_tenant(
    tenant: TenantCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    return tenant_use_cases.create_tenant(tenant, current_user=current_user)


@router.get("/tenants/{tenant_id}", response_model=TenantPublic)
def read_tenant(
    tenant_id: str,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.read_tenant(tenant_id, current_user=current_user)


@router.patch("/tenants/{tenant_id}", response_model=TenantPublic)
def update_tenant(
    tenant_id: str,
    tenant: TenantUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.update_tenant(
        tenant_id,
        tenant,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/tenants/{tenant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tenant(
    tenant_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    tenant_use_cases.delete_tenant(
        tenant_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/tenants/{tenant_id}/archive", response_model=TenantPublic)
def archive_tenant(
    tenant_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.archive_tenant(
        tenant_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/tenants/{tenant_id}/restore", response_model=TenantPublic)
def restore_tenant(
    tenant_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.restore_tenant(
        tenant_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/tenants/{tenant_id}/groups", response_model=list[GroupPublic])
def list_tenant_groups(
    tenant_id: str,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.list_tenant_groups(tenant_id, current_user=current_user)
