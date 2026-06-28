from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import tenants as tenant_use_cases
from backend.app.application.auth import get_current_tenant_admin, get_current_user
from backend.app.domain.tenants import TenantCreate, TenantPublic
from backend.app.domain.users import UserPublic


router = APIRouter()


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
