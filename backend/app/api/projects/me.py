from typing import Annotated
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request

from backend.app.application import tenants as tenant_use_cases
from backend.app.application.auth import get_current_user, oauth2_scheme, resolve_token
from backend.app.application.auth.tokens import decode_token
from backend.app.domain.projects import ProjectPublic
from backend.app.domain.service import IssuePublic
from backend.app.domain.tenants import CurrentProjectUpdate
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["System: Me"])


def _token_jti(request: Request, bearer_token: str | None) -> str:
    token = resolve_token(bearer_token, request)
    return decode_token(token)["jti"]


def _token_expires_at(request: Request, bearer_token: str | None) -> datetime:
    token = resolve_token(bearer_token, request)
    return datetime.fromtimestamp(decode_token(token)["exp"], tz=timezone.utc)


@router.get("/me/projects", response_model=list[ProjectPublic], tags=["Projects: Projects"])
def list_current_user_projects(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.list_current_user_projects(current_user=current_user)


@router.get("/me/current-project", response_model=ProjectPublic, tags=["Projects: Projects"])
def read_current_project(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.read_current_project(current_user=current_user)


@router.post("/me/current-project", response_model=ProjectPublic, tags=["Projects: Projects"])
def set_current_project(
    selection: CurrentProjectUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    bearer_token: Annotated[str | None, Depends(oauth2_scheme)],
):
    return tenant_use_cases.set_current_project(
        selection,
        current_user=current_user,
        token_jti=_token_jti(request, bearer_token),
        expires_at=_token_expires_at(request, bearer_token),
    )


@router.get("/me/issues", response_model=list[IssuePublic], tags=["Projects: Issues"])
def list_current_project_issues(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.list_current_project_issues(current_user=current_user)
