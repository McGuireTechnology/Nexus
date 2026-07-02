from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    person_id: str | None = Field(default=None, max_length=26)


class UserUpdate(BaseModel):
    username: str | None = Field(
        default=None,
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_.-]+$",
    )
    email: str | None = Field(default=None, min_length=3, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=128)
    person_id: str | None = Field(default=None, max_length=26)


class UserPublic(BaseModel):
    id: str
    username: str
    email: str
    person_id: str | None = None
    deactivated_at: datetime | None = None
    created_at: datetime


class CurrentUser(UserPublic):
    current_tenant_id: str
    current_project_id: str | None = None
    current_school_id: str | None = None
    current_school_year_id: str | None = None
    current_school_calendar_id: str | None = None


class GroupCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    project_id: str | None = Field(default=None, min_length=26, max_length=26)


class GroupUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    project_id: str | None = Field(default=None, min_length=26, max_length=26)


class GroupPublic(BaseModel):
    id: str
    tenant_id: str
    project_id: str | None = None
    name: str
    archived_at: datetime | None = None
    created_at: datetime


class GroupMembershipCreate(BaseModel):
    user_id: str | None = Field(default=None, min_length=26, max_length=26)
    member_group_id: str | None = Field(default=None, min_length=26, max_length=26)


class GroupMembershipPublic(BaseModel):
    id: str
    tenant_id: str
    member_type: Literal["user", "group"]
    user_id: str | None = None
    member_group_id: str | None = None
    created_at: datetime


__all__ = [
    "UserCreate",
    "CurrentUser",
    "GroupCreate",
    "GroupMembershipCreate",
    "GroupMembershipPublic",
    "GroupPublic",
    "GroupUpdate",
    "UserPublic",
    "UserUpdate",
]
