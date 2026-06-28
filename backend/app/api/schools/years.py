from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import SchoolYearCreate, SchoolYearPublic
from backend.app.domain.users import UserPublic


router = APIRouter()


@router.get("/school-years", response_model=list[SchoolYearPublic])
def list_school_years(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_years(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/school-years", response_model=SchoolYearPublic, status_code=status.HTTP_201_CREATED)
def create_school_year(
    request: Request,
    school_year: SchoolYearCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.create_school_year(
        school_year,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )