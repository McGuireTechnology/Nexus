from datetime import datetime

from pydantic import BaseModel, Field


class PersonCreate(BaseModel):
    current_identity_id: str | None = Field(default=None, max_length=26)


class PersonUpdate(BaseModel):
    current_identity_id: str | None = Field(default=None, max_length=26)


class CurrentIdentityUpdate(BaseModel):
    identity_id: str = Field(min_length=26, max_length=26)


class PersonPublic(BaseModel):
    id: str
    tenant_id: str
    current_identity_id: str | None = None
    archived_at: datetime | None = None
    created_at: datetime


class IdentityCreate(BaseModel):
    person_id: str | None = Field(default=None, min_length=26, max_length=26)
    last_name: str = Field(min_length=1, max_length=120)
    first_name: str = Field(min_length=1, max_length=120)
    middle_name: str | None = Field(default=None, max_length=120)


class IdentityUpdate(BaseModel):
    person_id: str | None = Field(default=None, min_length=26, max_length=26)
    last_name: str | None = Field(default=None, min_length=1, max_length=120)
    first_name: str | None = Field(default=None, min_length=1, max_length=120)
    middle_name: str | None = Field(default=None, max_length=120)


class IdentityPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    last_name: str
    first_name: str
    middle_name: str | None = None
    deactivated_at: datetime | None = None
    archived_at: datetime | None = None
    created_at: datetime


class ContactCreate(BaseModel):
    contact_type: str = Field(min_length=1, max_length=80)
    value: str = Field(min_length=1, max_length=255)
    label: str | None = Field(default=None, max_length=120)
    sort_order: int = 0


class ContactUpdate(BaseModel):
    contact_type: str | None = Field(default=None, min_length=1, max_length=80)
    value: str | None = Field(default=None, min_length=1, max_length=255)
    label: str | None = Field(default=None, max_length=120)
    sort_order: int | None = None


class ContactOrderItem(BaseModel):
    contact_id: str = Field(min_length=26, max_length=26)
    sort_order: int


class ContactOrderUpdate(BaseModel):
    contacts: list[ContactOrderItem]


class ContactPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    identity_id: str | None = None
    contact_type: str
    value: str
    label: str | None = None
    sort_order: int
    created_at: datetime


__all__ = [
    "ContactCreate",
    "ContactOrderUpdate",
    "ContactPublic",
    "ContactUpdate",
    "CurrentIdentityUpdate",
    "IdentityCreate",
    "IdentityPublic",
    "IdentityUpdate",
    "PersonCreate",
    "PersonPublic",
    "PersonUpdate",
]
