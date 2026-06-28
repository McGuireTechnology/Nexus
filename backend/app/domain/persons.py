from datetime import datetime

from pydantic import BaseModel, Field


class PersonCreate(BaseModel):
    current_identity_id: str | None = Field(default=None, max_length=26)


class PersonPublic(BaseModel):
    id: str
    tenant_id: str
    current_identity_id: str | None = None


class IdentityCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    last_name: str = Field(min_length=1, max_length=120)
    first_name: str = Field(min_length=1, max_length=120)
    middle_name: str | None = Field(default=None, max_length=120)


class IdentityPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    last_name: str
    first_name: str
    middle_name: str | None = None


__all__ = [
    "IdentityCreate",
    "IdentityPublic",
    "PersonCreate",
    "PersonPublic",
]