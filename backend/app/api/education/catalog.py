from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import (
    EmploymentAssignmentTypeCreate,
    EmploymentAssignmentTypePublic,
    EmploymentAssignmentTypeUpdate,
    SchoolGradeLevelCreate,
    SchoolGradeLevelPublic,
    SchoolGradeLevelUpdate,
)
from backend.app.domain.users import UserPublic


router = APIRouter()


@router.get("/school-grade-levels", response_model=list[SchoolGradeLevelPublic], tags=["Education: School Grade Levels"])
def list_school_grade_levels(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_school_grade_levels(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/school-grade-levels",
    response_model=SchoolGradeLevelPublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Education: School Grade Levels"],
)
def create_school_grade_level(
    request: Request,
    grade_level: SchoolGradeLevelCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.create_school_grade_level(
        grade_level,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get("/school-grade-levels/{grade_level_id}", response_model=SchoolGradeLevelPublic, tags=["Education: School Grade Levels"])
def read_school_grade_level(
    grade_level_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.read_school_grade_level(
        grade_level_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/school-grade-levels/{grade_level_id}", response_model=SchoolGradeLevelPublic, tags=["Education: School Grade Levels"])
def update_school_grade_level(
    grade_level_id: str,
    grade_level: SchoolGradeLevelUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.update_school_grade_level(
        grade_level_id,
        grade_level,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete(
    "/school-grade-levels/{grade_level_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Education: School Grade Levels"],
)
def delete_school_grade_level(
    grade_level_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    school_use_cases.delete_school_grade_level(
        grade_level_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/employment-assignment-types",
    response_model=list[EmploymentAssignmentTypePublic],
    tags=["Education: Employment Assignment Types"],
)
def list_employment_assignment_types(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.list_employment_assignment_types(
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post(
    "/employment-assignment-types",
    response_model=EmploymentAssignmentTypePublic,
    status_code=status.HTTP_201_CREATED,
    tags=["Education: Employment Assignment Types"],
)
def create_employment_assignment_type(
    request: Request,
    assignment_type: EmploymentAssignmentTypeCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.create_employment_assignment_type(
        assignment_type,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.get(
    "/employment-assignment-types/{assignment_type_id}",
    response_model=EmploymentAssignmentTypePublic,
    tags=["Education: Employment Assignment Types"],
)
def read_employment_assignment_type(
    assignment_type_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.read_employment_assignment_type(
        assignment_type_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch(
    "/employment-assignment-types/{assignment_type_id}",
    response_model=EmploymentAssignmentTypePublic,
    tags=["Education: Employment Assignment Types"],
)
def update_employment_assignment_type(
    assignment_type_id: str,
    assignment_type: EmploymentAssignmentTypeUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.update_employment_assignment_type(
        assignment_type_id,
        assignment_type,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete(
    "/employment-assignment-types/{assignment_type_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Education: Employment Assignment Types"],
)
def delete_employment_assignment_type(
    assignment_type_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    school_use_cases.delete_employment_assignment_type(
        assignment_type_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
