from datetime import date, datetime

from pydantic import BaseModel, Field


class SchoolCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class SchoolPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    created_at: datetime


class SchoolYearCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    start: date
    end: date


class SchoolYearPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    start: date
    end: date
    created_at: datetime


class SchoolCalendarCreate(BaseModel):
    school_id: str = Field(min_length=26, max_length=26)
    calendar_id: str = Field(min_length=26, max_length=26)
    name: str = Field(min_length=1, max_length=120)


class SchoolCalendarPublic(BaseModel):
    id: str
    tenant_id: str
    school_id: str
    calendar_id: str
    name: str
    created_at: datetime


class SchoolEnrollmentCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    calendar_id: str = Field(min_length=26, max_length=26)


class SchoolEnrollmentPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    calendar_id: str
    created_at: datetime


class SchoolEmploymentCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    start_date: date
    end_date: date | None = None


class SchoolEmploymentPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    start_date: date
    end_date: date | None = None
    created_at: datetime


class SchoolEmploymentAssignmentCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    school_id: str = Field(min_length=26, max_length=26)
    start_date: date
    end_date: date | None = None


class SchoolEmploymentAssignmentPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    school_id: str
    start_date: date
    end_date: date | None = None
    created_at: datetime


__all__ = [
    "SchoolCalendarCreate",
    "SchoolCalendarPublic",
    "SchoolCreate",
    "SchoolEmploymentAssignmentCreate",
    "SchoolEmploymentAssignmentPublic",
    "SchoolEmploymentCreate",
    "SchoolEmploymentPublic",
    "SchoolEnrollmentCreate",
    "SchoolEnrollmentPublic",
    "SchoolPublic",
    "SchoolYearCreate",
    "SchoolYearPublic",
]