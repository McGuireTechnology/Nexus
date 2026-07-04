from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class AssetManufacturerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class AssetManufacturerPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    created_at: datetime


class AssetTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    end_of_support_label: str | None = Field(default=None, max_length=120)


class AssetTypePublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    end_of_support_label: str | None = None
    created_at: datetime


class AssetModelCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    tracking_type: Literal["serialized", "countable"] = "serialized"
    asset_type_id: str = Field(min_length=26, max_length=26)
    manufacturer_id: str = Field(min_length=26, max_length=26)
    end_of_support: date | None = None


class AssetModelUpdate(AssetModelCreate):
    pass


class AssetModelPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    tracking_type: str
    asset_type_id: str
    manufacturer_id: str
    end_of_support: date | None = None
    created_at: datetime


class AssetCreate(BaseModel):
    model_id: str = Field(min_length=26, max_length=26)
    project_id: str | None = Field(default=None, min_length=26, max_length=26)
    name: str = Field(min_length=1, max_length=120)
    serial_number: str | None = Field(default=None, max_length=120)
    quantity: int = Field(default=1, ge=1)


class AssetUpdate(BaseModel):
    model_id: str | None = Field(default=None, min_length=26, max_length=26)
    project_id: str | None = Field(default=None, min_length=26, max_length=26)
    name: str | None = Field(default=None, min_length=1, max_length=120)
    serial_number: str | None = Field(default=None, max_length=120)
    quantity: int | None = Field(default=None, ge=1)


class AssetPublic(BaseModel):
    id: str
    tenant_id: str
    model_id: str
    project_id: str | None = None
    name: str
    serial_number: str | None = None
    quantity: int
    status: str
    archived_at: datetime | None = None
    retired_at: datetime | None = None
    disposed_at: datetime | None = None
    lost_at: datetime | None = None
    stolen_at: datetime | None = None
    created_at: datetime


class AssetAssignmentCreate(BaseModel):
    asset_id: str = Field(min_length=26, max_length=26)
    person_id: str | None = Field(default=None, max_length=26)
    location_id: str | None = Field(default=None, max_length=26)
    start_date: date
    end_date: date | None = None


class AssetAssignmentUpdate(BaseModel):
    person_id: str | None = Field(default=None, max_length=26)
    location_id: str | None = Field(default=None, max_length=26)
    start_date: date | None = None
    end_date: date | None = None


class AssetAssignmentPublic(BaseModel):
    id: str
    tenant_id: str
    asset_id: str
    person_id: str | None = None
    location_id: str | None = None
    start_date: date
    end_date: date | None = None
    created_at: datetime


AssetCirculationType = Literal[
    "issued_to_person",
    "returned_from_person",
    "moved_to_location",
    "received_at_location",
    "location_confirmation",
]


class AssetCirculationCreate(BaseModel):
    asset_id: str = Field(min_length=26, max_length=26)
    circulation_type: AssetCirculationType
    person_id: str | None = Field(default=None, max_length=26)
    location_id: str | None = Field(default=None, max_length=26)
    occurred_at: datetime | None = None
    notes: str | None = Field(default=None, max_length=2000)


class AssetCirculationPublic(BaseModel):
    id: str
    tenant_id: str
    asset_id: str
    circulation_type: str
    person_id: str | None = None
    location_id: str | None = None
    occurred_at: datetime
    notes: str | None = None
    created_at: datetime


AssetRepairStatus = Literal["open", "in_progress", "resolved", "cancelled"]
AssetRepairPriority = Literal["low", "normal", "high", "critical"]


class AssetRepairCreate(BaseModel):
    asset_id: str = Field(min_length=26, max_length=26)
    title: str = Field(min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    location_id: str | None = Field(default=None, max_length=26)
    status: AssetRepairStatus = "open"
    priority: AssetRepairPriority = "normal"
    reported_at: datetime | None = None
    resolved_at: datetime | None = None


class AssetRepairPublic(BaseModel):
    id: str
    issue_id: str
    tenant_id: str
    asset_id: str
    title: str
    description: str | None = None
    location_id: str | None = None
    status: str
    priority: str
    reported_at: datetime
    resolved_at: datetime | None = None
    created_at: datetime


__all__ = [
    "AssetAssignmentCreate",
    "AssetAssignmentPublic",
    "AssetAssignmentUpdate",
    "AssetCirculationCreate",
    "AssetCirculationPublic",
    "AssetCirculationType",
    "AssetCreate",
    "AssetManufacturerCreate",
    "AssetManufacturerPublic",
    "AssetModelCreate",
    "AssetModelPublic",
    "AssetModelUpdate",
    "AssetPublic",
    "AssetUpdate",
    "AssetRepairCreate",
    "AssetRepairPriority",
    "AssetRepairPublic",
    "AssetRepairStatus",
    "AssetTypeCreate",
    "AssetTypePublic",
]
