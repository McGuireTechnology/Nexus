from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import SchoolEmploymentCreate, SchoolEmploymentPublic
from backend.app.domain.users import UserPublic


router = APIRouter()


@router.get("/school-employments", response_model=list[SchoolEmploymentPublic])
def list_school_employments(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_employments(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/school-employments",
    response_model=SchoolEmploymentPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_school_employment(
    request: Request,
    school_employment: SchoolEmploymentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.create_school_employment(
        school_employment,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )