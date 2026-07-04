from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from backend.app.application import schools as school_use_cases
from backend.app.application.auth import get_current_user
from backend.app.domain.schools import SchoolCreate, SchoolPublic, SchoolUpdate
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["Education: Schools"])


@router.get("/schools", response_model=list[SchoolPublic])
def list_schools(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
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


@router.get("/schools/{school_id}", response_model=SchoolPublic)
def read_school(
    school_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.read_school(
        school_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.patch("/schools/{school_id}", response_model=SchoolPublic)
def update_school(
    school_id: str,
    school: SchoolUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.update_school(
        school_id,
        school,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.delete("/schools/{school_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_school(
    school_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    school_use_cases.delete_school(
        school_id,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/schools/{school_id}/archive", response_model=SchoolPublic)
def archive_school(
    school_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_archived(
        school_id,
        archived=True,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


@router.post("/schools/{school_id}/restore", response_model=SchoolPublic)
def restore_school(
    school_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return school_use_cases.set_school_archived(
        school_id,
        archived=False,
        tenant_filter=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )
