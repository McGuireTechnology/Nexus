from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import (
    SchoolEmploymentAssignmentCreate,
    SchoolEmploymentAssignmentPublic,
    SchoolEmploymentAssignmentUpdate,
)
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Education: School Employment Assignments"])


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
    assignment: SchoolEmploymentAssignmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.create_school_employment_assignment(
        assignment,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get(
    "/school-employment-assignments/{assignment_id}",
    response_model=SchoolEmploymentAssignmentPublic,
)
def read_school_employment_assignment(
    assignment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.read_school_employment_assignment(
        assignment_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch(
    "/school-employment-assignments/{assignment_id}",
    response_model=SchoolEmploymentAssignmentPublic,
)
def update_school_employment_assignment(
    assignment_id: str,
    assignment: SchoolEmploymentAssignmentUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.update_school_employment_assignment(
        assignment_id,
        assignment,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete(
    "/school-employment-assignments/{assignment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_school_employment_assignment(
    assignment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    school_use_cases.delete_school_employment_assignment(
        assignment_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/school-employment-assignments/{assignment_id}/start",
    response_model=SchoolEmploymentAssignmentPublic,
)
def start_school_employment_assignment(
    assignment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_employment_assignment_status(
        assignment_id,
        status_value="active",
        close_end_date=False,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/school-employment-assignments/{assignment_id}/end",
    response_model=SchoolEmploymentAssignmentPublic,
)
def end_school_employment_assignment(
    assignment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_employment_assignment_status(
        assignment_id,
        status_value="ended",
        close_end_date=True,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/school-employment-assignments/{assignment_id}/reactivate",
    response_model=SchoolEmploymentAssignmentPublic,
)
def reactivate_school_employment_assignment(
    assignment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_employment_assignment_status(
        assignment_id,
        status_value="active",
        close_end_date=False,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get(
    "/school-employments/{school_employment_id}/assignments",
    response_model=list[SchoolEmploymentAssignmentPublic],
    tags=["Education: School Employments"],
)
def list_school_employment_assignments_for_employment(
    school_employment_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_employment_assignments_filtered(
        school_employment_id=school_employment_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/school-employments/{school_employment_id}/assignments",
    response_model=SchoolEmploymentAssignmentPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Education: School Employments"],
)
def create_school_employment_assignment_for_employment(
    school_employment_id: str,
    request: Request,
    assignment: SchoolEmploymentAssignmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    employment = school_use_cases.read_school_employment(
        school_employment_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    assignment.person_id = employment.person_id
    return school_use_cases.create_school_employment_assignment(
        assignment,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get(
    "/schools/{school_id}/employment-assignments",
    response_model=list[SchoolEmploymentAssignmentPublic],
    tags=["Education: Schools"],
)
def list_school_employment_assignments_for_school(
    school_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_employment_assignments_filtered(
        school_id=school_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get(
    "/school-calendars/{school_calendar_id}/employment-assignments",
    response_model=list[SchoolEmploymentAssignmentPublic],
    tags=["Education: School Calendars"],
)
def list_school_employment_assignments_for_calendar(
    school_calendar_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_employment_assignments_filtered(
        school_calendar_id=school_calendar_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get(
    "/persons/{person_id}/school-employment-assignments",
    response_model=list[SchoolEmploymentAssignmentPublic],
    tags=["Census: Persons"],
)
def list_school_employment_assignments_for_person(
    person_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_employment_assignments_filtered(
        person_id=person_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
