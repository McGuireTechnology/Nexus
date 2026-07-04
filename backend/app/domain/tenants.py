from datetime import datetime

from pydantic import BaseModel, Field


class TenantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    key: str | None = Field(default=None, min_length=1, max_length=32)


class TenantUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    key: str | None = Field(default=None, min_length=1, max_length=32)


class CurrentTenantUpdate(BaseModel):
    tenant_id: str = Field(min_length=1, max_length=26)


class CurrentProjectUpdate(BaseModel):
    project_id: str = Field(min_length=1, max_length=26)


class CurrentSchoolUpdate(BaseModel):
    school_id: str = Field(min_length=1, max_length=26)


class CurrentSchoolYearUpdate(BaseModel):
    school_year_id: str = Field(min_length=1, max_length=26)


class CurrentSchoolCalendarUpdate(BaseModel):
    school_calendar_id: str = Field(min_length=1, max_length=26)


class UserPreferenceUpdate(BaseModel):
    default_tenant_id: str | None = Field(default=None, min_length=1, max_length=26)
    default_project_id: str | None = Field(default=None, min_length=26, max_length=26)
    default_school_id: str | None = Field(default=None, min_length=26, max_length=26)
    default_school_year_id: str | None = Field(default=None, min_length=26, max_length=26)
    default_school_calendar_id: str | None = Field(default=None, min_length=26, max_length=26)


class UserPreferencePublic(BaseModel):
    user_id: str
    default_tenant_id: str
    default_project_id: str | None = None
    default_school_id: str | None = None
    default_school_year_id: str | None = None
    default_school_calendar_id: str | None = None
    created_at: datetime
    updated_at: datetime


class UserSessionPublic(BaseModel):
    id: str
    current_tenant_id: str
    current_project_id: str | None = None
    current_school_id: str | None = None
    current_school_year_id: str | None = None
    current_school_calendar_id: str | None = None
    is_current: bool
    expires_at: datetime
    created_at: datetime
    updated_at: datetime


class TenantPublic(BaseModel):
    id: str
    name: str
    key: str
    tenant_admin_group_id: str
    tenant_users_group_id: str
    archived_at: datetime | None
    created_at: datetime


class TenantScopeOption(BaseModel):
    id: str
    name: str
    key: str


class TenantScopePublic(BaseModel):
    tenants: list[TenantScopeOption]
    can_select_all: bool


__all__ = [
    "TenantCreate",
    "CurrentProjectUpdate",
    "CurrentSchoolCalendarUpdate",
    "CurrentSchoolUpdate",
    "CurrentSchoolYearUpdate",
    "CurrentTenantUpdate",
    "TenantUpdate",
    "TenantPublic",
    "TenantScopeOption",
    "TenantScopePublic",
    "UserPreferencePublic",
    "UserPreferenceUpdate",
    "UserSessionPublic",
]
