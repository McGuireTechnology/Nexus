from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import (
    SchoolEnrollmentCreate,
    SchoolEnrollmentPublic,
    SchoolEnrollmentUpdate,
)
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Education: School Enrollments"])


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


@router.get("/school-enrollments/{school_enrollment_id}", response_model=SchoolEnrollmentPublic)
def read_school_enrollment(
    school_enrollment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.read_school_enrollment(
        school_enrollment_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/school-enrollments/{school_enrollment_id}", response_model=SchoolEnrollmentPublic)
def update_school_enrollment(
    school_enrollment_id: str,
    school_enrollment: SchoolEnrollmentUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.update_school_enrollment(
        school_enrollment_id,
        school_enrollment,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/school-enrollments/{school_enrollment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_school_enrollment(
    school_enrollment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    school_use_cases.delete_school_enrollment(
        school_enrollment_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/school-enrollments/{school_enrollment_id}/withdraw", response_model=SchoolEnrollmentPublic)
def withdraw_school_enrollment(
    school_enrollment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_enrollment_status(
        school_enrollment_id,
        status_value="withdrawn",
        timestamp_column="withdrawn_at",
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/school-enrollments/{school_enrollment_id}/reenroll", response_model=SchoolEnrollmentPublic)
def reenroll_school_enrollment(
    school_enrollment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_enrollment_status(
        school_enrollment_id,
        status_value="enrolled",
        timestamp_column=None,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/school-enrollments/{school_enrollment_id}/graduate", response_model=SchoolEnrollmentPublic)
def graduate_school_enrollment(
    school_enrollment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_enrollment_status(
        school_enrollment_id,
        status_value="graduated",
        timestamp_column="graduated_at",
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/school-enrollments/{school_enrollment_id}/transfer", response_model=SchoolEnrollmentPublic)
def transfer_school_enrollment(
    school_enrollment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_enrollment_status(
        school_enrollment_id,
        status_value="transferred",
        timestamp_column="transferred_at",
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/persons/{person_id}/school-enrollments", response_model=list[SchoolEnrollmentPublic], tags=["Census: Persons"])
def list_school_enrollments_for_person(
    person_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_enrollments_filtered(
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get(
    "/school-calendars/{school_calendar_id}/enrollments",
    response_model=list[SchoolEnrollmentPublic],
    tags=["Education: School Calendars"],
)
def list_school_enrollments_for_calendar(
    school_calendar_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_enrollments_filtered(
        calendar_id=school_calendar_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/school-calendars/{school_calendar_id}/enrollments",
    response_model=SchoolEnrollmentPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Education: School Calendars"],
)
def create_school_enrollment_for_calendar(
    school_calendar_id: str,
    request: Request,
    school_enrollment: SchoolEnrollmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    school_enrollment.calendar_id = school_calendar_id
    return school_use_cases.create_school_enrollment(
        school_enrollment,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/schools/{school_id}/enrollments", response_model=list[SchoolEnrollmentPublic], tags=["Education: Schools"])
def list_school_enrollments_for_school(
    school_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_enrollments_filtered(
        school_id=school_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get(
    "/school-years/{school_year_id}/enrollments",
    response_model=list[SchoolEnrollmentPublic],
    tags=["Education: School Years"],
)
def list_school_enrollments_for_school_year(
    school_year_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_enrollments_filtered(
        school_year_id=school_year_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
