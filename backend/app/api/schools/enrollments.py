from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import SchoolEnrollmentCreate, SchoolEnrollmentPublic
from backend.app.domain.users import UserPublic


router = APIRouter()


@router.get("/school-enrollments", response_model=list[SchoolEnrollmentPublic])
def list_school_enrollments(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_enrollments(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/school-enrollments",
    response_model=SchoolEnrollmentPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_school_enrollment(
    request: Request,
    school_enrollment: SchoolEnrollmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.create_school_enrollment(
        school_enrollment,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )