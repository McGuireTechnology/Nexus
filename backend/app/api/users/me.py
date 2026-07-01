from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from backend.app.application import auth as auth_use_cases
from backend.app.application import tenants as tenant_use_cases
from backend.app.application.auth import (
    clear_auth_cookie,
    get_current_user,
    oauth2_scheme,
    resolve_token,
    set_auth_cookie,
)
from backend.app.application.auth.tokens import decode_token
from backend.app.domain.auth import SignOutResponse, TokenResponse
from backend.app.domain.tenants import UserPreferencePublic, UserPreferenceUpdate, UserSessionPublic
from backend.app.domain.users import GroupPublic, UserCreate, UserPublic


router = APIRouter(tags=["me"])


def _token_jti(request: Request, bearer_token: str | None) -> str:
    token = resolve_token(bearer_token, request)
    return decode_token(token)["jti"]


@router.post("/me/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def sign_up(user: UserCreate, response: Response):
    access_token, created_user = auth_use_cases.sign_up_user(user)
    set_auth_cookie(response, access_token)
    return {"access_token": access_token, "user": created_user}


@router.post("/me/signin", response_model=TokenResponse)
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


@router.post("/me/signout", response_model=SignOutResponse)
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


@router.get("/me", response_model=UserPublic)
def read_me(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return current_user


@router.get("/me/groups", response_model=list[GroupPublic])
def list_current_user_groups(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.list_current_user_groups(current_user=current_user)


@router.get("/me/sessions", response_model=list[UserSessionPublic])
def list_current_user_sessions(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    bearer_token: Annotated[str | None, Depends(oauth2_scheme)],
):
    return tenant_use_cases.list_current_user_sessions(
        current_user=current_user,
        token_jti=_token_jti(request, bearer_token),
    )


@router.delete("/me/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_current_user_session(
    session_id: str,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    tenant_use_cases.delete_current_user_session(
        session_id,
        current_user=current_user,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me/preferences", response_model=UserPreferencePublic)
def read_current_user_preferences(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.read_current_user_preferences(current_user=current_user)


@router.patch("/me/preferences", response_model=UserPreferencePublic)
def update_current_user_preferences(
    preferences: UserPreferenceUpdate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    return tenant_use_cases.update_current_user_preferences(
        preferences,
        current_user=current_user,
    )
