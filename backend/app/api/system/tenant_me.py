from typing import Annotated
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request

from backend.app.application import tenants as tenant_use_cases
from backend.app.application.auth import get_current_user, oauth2_scheme, resolve_token
from backend.app.application.auth.tokens import decode_token
from backend.app.domain.tenants import CurrentTenantUpdate, TenantPublic
from backend.app.domain.users import UserPublic


router = APIRouter(tags=["System: Me"])


def _token_jti(request: Request, bearer_token: str | None) -> str:
    token = resolve_token(bearer_token, request)
    return decode_token(token)["jti"]


def _token_expires_at(request: Request, bearer_token: str | None) -> datetime:
    token = resolve_token(bearer_token, request)
    return datetime.fromtimestamp(decode_token(token)["exp"], tz=timezone.utc)


@router.get("/me/tenants", response_model=list[TenantPublic], tags=["System: Tenants"])
def list_current_user_tenants(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.list_current_user_tenants(current_user=current_user)


@router.get("/me/current-tenant", response_model=TenantPublic, tags=["System: Tenants"])
def read_current_tenant(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.read_current_tenant(current_user=current_user)


@router.post("/me/current-tenant", response_model=TenantPublic, tags=["System: Tenants"])
def set_current_tenant(
    selection: CurrentTenantUpdate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    bearer_token: Annotated[str | None, Depends(oauth2_scheme)],
):
    return tenant_use_cases.set_current_tenant(
        selection,
        current_user=current_user,
        token_jti=_token_jti(request, bearer_token),
        expires_at=_token_expires_at(request, bearer_token),
    )
