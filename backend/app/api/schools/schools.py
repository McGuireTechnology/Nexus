from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import SchoolCreate, SchoolPublic
from backend.app.domain.users import UserPublic


router = APIRouter()


@router.get("/schools", response_model=list[SchoolPublic])
def list_schools(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return school_use_cases.list_schools(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/schools", response_model=SchoolPublic, status_code=status.HTTP_201_CREATED)
def create_school(
    request: Request,
    school: SchoolCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.create_school(
        school,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )