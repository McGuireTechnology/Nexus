from datetime import datetime

from pydantic import BaseModel, Field


class LocationTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class LocationTypePublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    created_at: datetime


class LocationCreate(BaseModel):
    parent_id: str | None = Field(default=None, max_length=26)
    name: str = Field(min_length=1, max_length=120)
    type_id: str = Field(min_length=26, max_length=26)


class LocationPublic(BaseModel):
    id: str
    tenant_id: str
    parent_id: str | None = None
    name: str
    type_id: str
    created_at: datetime


__all__ = [
    "LocationCreate",
    "LocationPublic",
    "LocationTypeCreate",
    "LocationTypePublic",
]