from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import SchoolYearCreate, SchoolYearPublic, SchoolYearUpdate
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Education: School Years"])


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


@router.get("/school-years/{school_year_id}", response_model=SchoolYearPublic)
def read_school_year(
    school_year_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.read_school_year(
        school_year_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/school-years/{school_year_id}", response_model=SchoolYearPublic)
def update_school_year(
    school_year_id: str,
    school_year: SchoolYearUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.update_school_year(
        school_year_id,
        school_year,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/school-years/{school_year_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_school_year(
    school_year_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    school_use_cases.delete_school_year(
        school_year_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/school-years/{school_year_id}/archive", response_model=SchoolYearPublic)
def archive_school_year(
    school_year_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_year_archived(
        school_year_id,
        archived=True,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/school-years/{school_year_id}/restore", response_model=SchoolYearPublic)
def restore_school_year(
    school_year_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_year_archived(
        school_year_id,
        archived=False,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/school-years/{school_year_id}/make-current", response_model=SchoolYearPublic)
def make_school_year_current(
    school_year_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.make_school_year_current(
        school_year_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
