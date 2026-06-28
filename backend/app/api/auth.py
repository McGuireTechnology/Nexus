from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from backend.app.application import auth as auth_use_cases
from backend.app.application.auth import (
    clear_auth_cookie,
    get_current_user,
    oauth2_scheme,
    resolve_token,
    set_auth_cookie,
)
from backend.app.domain.auth import SignOutResponse, TokenResponse
from backend.app.domain.tenants import TenantScopePublic
from backend.app.domain.users import (
    UserCreate,
    UserPublic,
)


router = APIRouter()


@router.post("/auth/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def sign_up(user: UserCreate, response: Response):
    access_token, created_user = auth_use_cases.sign_up_user(user)
    set_auth_cookie(response, access_token)
    return {"access_token": access_token, "user": created_user}


@router.post("/auth/token", response_model=TokenResponse)
def sign_in(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    response: Response,
):
    access_token, public_user = auth_use_cases.sign_in_user(
        form_data.username,
        form_data.password,
    )
    set_auth_cookie(response, access_token)
    return {"access_token": access_token, "user": public_user}


@router.post("/auth/signout", response_model=SignOutResponse)
def sign_out(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    request: Request,
    response: Response,
    bearer_token: Annotated[str | None, Depends(oauth2_scheme)],
):
    token = resolve_token(bearer_token, request)
    auth_use_cases.sign_out_user(current_user, token)
    clear_auth_cookie(response)
    return {"status": "signed out"}


@router.get("/auth/me", response_model=UserPublic)
def read_current_user(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return current_user


@router.get("/auth/tenant-scope", response_model=TenantScopePublic)
def read_tenant_scope(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return auth_use_cases.get_tenant_scope(current_user)
