from datetime import datetime

from pydantic import BaseModel, Field


class TenantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class TenantPublic(BaseModel):
    id: str
    name: str
    tenant_admin_group_id: str
    tenant_users_group_id: str
    created_at: datetime


class TenantScopeOption(BaseModel):
    id: str
    name: str


class TenantScopePublic(BaseModel):
    tenants: list[TenantScopeOption]
    can_select_all: bool


__all__ = [
    "TenantCreate",
    "TenantPublic",
    "TenantScopeOption",
    "TenantScopePublic",
]