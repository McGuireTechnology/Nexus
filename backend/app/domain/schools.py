from datetime import date, datetime

from pydantic import BaseModel, Field


class SchoolCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    key: str | None = Field(default=None, min_length=1, max_length=32)


class SchoolUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    key: str | None = Field(default=None, min_length=1, max_length=32)


class SchoolPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    key: str
    archived_at: datetime | None = None
    created_at: datetime


class SchoolYearCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    key: str | None = Field(default=None, min_length=1, max_length=32)
    start: date
    end: date


class SchoolYearUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    key: str | None = Field(default=None, min_length=1, max_length=32)
    start: date | None = None
    end: date | None = None


class SchoolYearPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    key: str
    start: date
    end: date
    archived_at: datetime | None = None
    is_current: bool = False
    created_at: datetime


class SchoolCalendarCreate(BaseModel):
    school_id: str = Field(min_length=26, max_length=26)
    calendar_id: str = Field(min_length=26, max_length=26)
    name: str = Field(min_length=1, max_length=120)
    key: str | None = Field(default=None, min_length=1, max_length=32)


class SchoolCalendarPublic(BaseModel):
    id: str
    tenant_id: str
    school_id: str
    calendar_id: str
    name: str
    key: str
    created_at: datetime


class SchoolEnrollmentCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    calendar_id: str = Field(min_length=26, max_length=26)


class SchoolEnrollmentUpdate(BaseModel):
    person_id: str | None = Field(default=None, min_length=26, max_length=26)
    calendar_id: str | None = Field(default=None, min_length=26, max_length=26)


class SchoolEnrollmentPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    calendar_id: str
    status: str = "enrolled"
    withdrawn_at: datetime | None = None
    graduated_at: datetime | None = None
    transferred_at: datetime | None = None
    created_at: datetime


class SchoolEmploymentCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    start_date: date
    end_date: date | None = None


class SchoolEmploymentUpdate(BaseModel):
    person_id: str | None = Field(default=None, min_length=26, max_length=26)
    start_date: date | None = None
    end_date: date | None = None


class SchoolEmploymentPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    start_date: date
    end_date: date | None = None
    status: str = "active"
    created_at: datetime


class SchoolEmploymentAssignmentCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    school_id: str = Field(min_length=26, max_length=26)
    start_date: date
    end_date: date | None = None


class SchoolEmploymentAssignmentUpdate(BaseModel):
    person_id: str | None = Field(default=None, min_length=26, max_length=26)
    school_id: str | None = Field(default=None, min_length=26, max_length=26)
    start_date: date | None = None
    end_date: date | None = None


class SchoolEmploymentAssignmentPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    school_id: str
    start_date: date
    end_date: date | None = None
    status: str = "active"
    created_at: datetime


class SchoolGradeLevelCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    sort_order: int = 0


class SchoolGradeLevelUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    sort_order: int | None = None


class SchoolGradeLevelPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    sort_order: int
    created_at: datetime


class EmploymentAssignmentTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class EmploymentAssignmentTypeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)


class EmploymentAssignmentTypePublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    created_at: datetime


__all__ = [
    "EmploymentAssignmentTypeCreate",
    "EmploymentAssignmentTypePublic",
    "EmploymentAssignmentTypeUpdate",
    "SchoolCalendarCreate",
    "SchoolCalendarPublic",
    "SchoolCreate",
    "SchoolEmploymentAssignmentCreate",
    "SchoolEmploymentAssignmentPublic",
    "SchoolEmploymentAssignmentUpdate",
    "SchoolEmploymentCreate",
    "SchoolEmploymentPublic",
    "SchoolEmploymentUpdate",
    "SchoolEnrollmentCreate",
    "SchoolEnrollmentPublic",
    "SchoolEnrollmentUpdate",
    "SchoolGradeLevelCreate",
    "SchoolGradeLevelPublic",
    "SchoolGradeLevelUpdate",
    "SchoolPublic",
    "SchoolUpdate",
    "SchoolYearCreate",
    "SchoolYearPublic",
    "SchoolYearUpdate",
]
