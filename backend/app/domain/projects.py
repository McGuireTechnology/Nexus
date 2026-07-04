from datetime import datetime

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    key: str | None = Field(default=None, min_length=1, max_length=32)
    description: str | None = Field(default=None, max_length=2000)


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    key: str | None = Field(default=None, min_length=1, max_length=32)
    description: str | None = Field(default=None, max_length=2000)


class ProjectPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    key: str
    description: str | None = None
    archived_at: datetime | None = None
    created_at: datetime


__all__ = [
    "ProjectCreate",
    "ProjectPublic",
    "ProjectUpdate",
]
