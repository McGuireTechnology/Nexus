from pydantic import BaseModel

from backend.app.domain.users import UserPublic


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserPublic


class SignOutResponse(BaseModel):
    status: str


__all__ = ["SignOutResponse", "TokenResponse"]