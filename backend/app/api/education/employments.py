from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import (
    SchoolEmploymentCreate,
    SchoolEmploymentPublic,
    SchoolEmploymentUpdate,
)
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Education: School Employments"])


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


@router.get("/school-employments/{school_employment_id}", response_model=SchoolEmploymentPublic)
def read_school_employment(
    school_employment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.read_school_employment(
        school_employment_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/school-employments/{school_employment_id}", response_model=SchoolEmploymentPublic)
def update_school_employment(
    school_employment_id: str,
    school_employment: SchoolEmploymentUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.update_school_employment(
        school_employment_id,
        school_employment,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/school-employments/{school_employment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_school_employment(
    school_employment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    school_use_cases.delete_school_employment(
        school_employment_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/school-employments/{school_employment_id}/hire", response_model=SchoolEmploymentPublic)
def hire_school_employment(
    school_employment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_employment_status(
        school_employment_id,
        status_value="active",
        close_end_date=False,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/school-employments/{school_employment_id}/terminate", response_model=SchoolEmploymentPublic)
def terminate_school_employment(
    school_employment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_employment_status(
        school_employment_id,
        status_value="terminated",
        close_end_date=True,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/school-employments/{school_employment_id}/reactivate", response_model=SchoolEmploymentPublic)
def reactivate_school_employment(
    school_employment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_employment_status(
        school_employment_id,
        status_value="active",
        close_end_date=False,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/school-employments/{school_employment_id}/retire", response_model=SchoolEmploymentPublic)
def retire_school_employment(
    school_employment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_employment_status(
        school_employment_id,
        status_value="retired",
        close_end_date=True,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/persons/{person_id}/school-employments", response_model=list[SchoolEmploymentPublic], tags=["Census: Persons"])
def list_school_employments_for_person(
    person_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_employments_for_person(
        person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
