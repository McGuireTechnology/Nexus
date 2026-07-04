from typing import Annotated
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request

from backend.app.application import tenants as tenant_use_cases
from backend.app.application.auth import get_current_user, oauth2_scheme, resolve_token
from backend.app.application.auth.tokens import decode_token
from backend.app.domain.schools import SchoolCalendarPublic, SchoolPublic, SchoolYearPublic
from backend.app.domain.tenants import (
    CurrentSchoolCalendarUpdate,
    CurrentSchoolUpdate,
    CurrentSchoolYearUpdate,
)
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["System: Me"])


def _token_jti(request: Request, bearer_token: str | None) -> str:
    token = resolve_token(bearer_token, request)
    return decode_token(token)["jti"]


def _token_expires_at(request: Request, bearer_token: str | None) -> datetime:
    token = resolve_token(bearer_token, request)
    return datetime.fromtimestamp(decode_token(token)["exp"], tz=timezone.utc)


@router.get("/me/schools", response_model=list[SchoolPublic], tags=["Education: Schools"])
def list_current_user_schools(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.list_current_user_schools(current_user=current_user)


@router.get("/me/current-school", response_model=SchoolPublic, tags=["Education: Schools"])
def read_current_school(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.read_current_school(current_user=current_user)


@router.post("/me/current-school", response_model=SchoolPublic, tags=["Education: Schools"])
def set_current_school(
    selection: CurrentSchoolUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    bearer_token: Annotated[str | None, Depends(oauth2_scheme)],
):
    return tenant_use_cases.set_current_school(
        selection,
        current_user=current_user,
        token_jti=_token_jti(request, bearer_token),
        expires_at=_token_expires_at(request, bearer_token),
    )


@router.get("/me/school-years", response_model=list[SchoolYearPublic], tags=["Education: School Years"])
def list_current_user_school_years(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.list_current_user_school_years(current_user=current_user)


@router.get("/me/current-school-year", response_model=SchoolYearPublic, tags=["Education: School Years"])
def read_current_school_year(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.read_current_school_year(current_user=current_user)


@router.post("/me/current-school-year", response_model=SchoolYearPublic, tags=["Education: School Years"])
def set_current_school_year(
    selection: CurrentSchoolYearUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    bearer_token: Annotated[str | None, Depends(oauth2_scheme)],
):
    return tenant_use_cases.set_current_school_year(
        selection,
        current_user=current_user,
        token_jti=_token_jti(request, bearer_token),
        expires_at=_token_expires_at(request, bearer_token),
    )


@router.get("/me/school-calendars", response_model=list[SchoolCalendarPublic], tags=["Education: School Calendars"])
def list_current_user_school_calendars(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.list_current_user_school_calendars(current_user=current_user)


@router.get("/me/current-school-calendar", response_model=SchoolCalendarPublic, tags=["Education: School Calendars"])
def read_current_school_calendar(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.read_current_school_calendar(current_user=current_user)


@router.post("/me/current-school-calendar", response_model=SchoolCalendarPublic, tags=["Education: School Calendars"])
def set_current_school_calendar(
    selection: CurrentSchoolCalendarUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    bearer_token: Annotated[str | None, Depends(oauth2_scheme)],
):
    return tenant_use_cases.set_current_school_calendar(
        selection,
        current_user=current_user,
        token_jti=_token_jti(request, bearer_token),
        expires_at=_token_expires_at(request, bearer_token),
    )
