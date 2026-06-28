from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import (
    SchoolEmploymentAssignmentCreate,
    SchoolEmploymentAssignmentPublic,
)
from backend.app.domain.users import UserPublic


router = APIRouter()


@router.get(
    "/school-employment-assignments",
    response_model=list[SchoolEmploymentAssignmentPublic],
)
def list_school_employment_assignments(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_employment_assignments(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/school-employment-assignments",
    response_model=SchoolEmploymentAssignmentPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_school_employment_assignment(
    request: Request,
    school_employment_assignment: SchoolEmploymentAssignmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.create_school_employment_assignment(
        school_employment_assignment,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )