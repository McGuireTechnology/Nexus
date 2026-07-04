from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import SchoolCalendarCreate, SchoolCalendarPublic
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Education: School Calendars"])


@router.get("/school-calendars", response_model=list[SchoolCalendarPublic])
def list_school_calendars(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_calendars(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/school-calendars",
    response_model=SchoolCalendarPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_school_calendar(
    request: Request,
    school_calendar: SchoolCalendarCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.create_school_calendar(
        school_calendar,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/schools/{school_id}/calendars", response_model=list[SchoolCalendarPublic], tags=["Education: Schools"])
def list_school_calendars_for_school(
    school_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_calendars_for_school(
        school_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/schools/{school_id}/calendars",
    response_model=SchoolCalendarPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Education: Schools"],
)
def create_school_calendar_for_school(
    school_id: str,
    request: Request,
    school_calendar: SchoolCalendarCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    school_calendar.school_id = school_id
    return school_use_cases.create_school_calendar(
        school_calendar,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get(
    "/school-years/{school_year_id}/calendars",
    response_model=list[SchoolCalendarPublic],
    tags=["Education: School Years"],
)
def list_school_calendars_for_school_year(
    school_year_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_calendars_for_school_year(
        school_year_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
