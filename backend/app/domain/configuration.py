from datetime import datetime

from pydantic import BaseModel, Field


class ConfigurationItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    ci_type: str | None = Field(default=None, max_length=80)
    description: str | None = Field(default=None, max_length=2000)


class ConfigurationItemUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    ci_type: str | None = Field(default=None, max_length=80)
    description: str | None = Field(default=None, max_length=2000)


class ConfigurationItemPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    ci_type: str | None = None
    description: str | None = None
    archived_at: datetime | None = None
    created_at: datetime


class ConfigurationRelationshipCreate(BaseModel):
    target_ci_id: str = Field(min_length=26, max_length=26)
    relationship_type: str = Field(min_length=1, max_length=80)


class ConfigurationRelationshipPublic(BaseModel):
    id: str
    tenant_id: str
    source_ci_id: str
    target_ci_id: str
    relationship_type: str
    created_at: datetime


__all__ = [
    "ConfigurationItemCreate",
    "ConfigurationItemPublic",
    "ConfigurationItemUpdate",
    "ConfigurationRelationshipCreate",
    "ConfigurationRelationshipPublic",
]
