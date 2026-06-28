from datetime import datetime

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    person_id: str | None = Field(default=None, max_length=26)


class UserPublic(BaseModel):
    id: str
    username: str
    email: str
    tenant_id: str
    person_id: str | None = None
    created_at: datetime


class UserGroupCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class UserGroupPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    created_at: datetime


class UserGroupMembershipCreate(BaseModel):
    user_id: str = Field(min_length=26, max_length=26)
    user_group_id: str = Field(min_length=26, max_length=26)


class UserGroupMembershipPublic(BaseModel):
    id: str
    tenant_id: str
    user_id: str
    user_group_id: str
    created_at: datetime


__all__ = [
    "UserCreate",
    "UserGroupCreate",
    "UserGroupMembershipCreate",
    "UserGroupMembershipPublic",
    "UserGroupPublic",
    "UserPublic",
]