from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import SchoolCalendarCreate, SchoolCalendarPublic
from backend.app.domain.users import UserPublic


router = APIRouter()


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