import os
import re
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Annotated

import jwt
import psycopg
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from psycopg.rows import dict_row
from pydantic import BaseModel, Field
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from backend.app.ids import generate_ulid


def read_app_version() -> str:
    version_path = Path(__file__).resolve().parents[2] / "VERSIONS"

    if version_path.exists():
        return version_path.read_text(encoding="utf-8").strip()

    return os.getenv("APP_VERSION", "0.0.0")


DATABASE_URL = os.getenv("DATABASE_URL")
APP_VERSION = read_app_version()
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-me-in-production")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

password_hash = PasswordHash((Argon2Hasher(),))
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

app = FastAPI(
    title="Assets API",
    version=APP_VERSION,
    description="Backend API for Assets by McGuire Technology.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://app.localhost",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class UserPublic(BaseModel):
    id: str
    username: str
    email: str
    created_at: datetime


class AssetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    serial_number: str = Field(min_length=1, max_length=120)


class AssetPublic(BaseModel):
    id: str
    name: str
    serial_number: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserPublic


class SignOutResponse(BaseModel):
    status: str


class HealthResponse(BaseModel):
    status: str
    database: str
    version: str


def require_database_url() -> str:
    if not DATABASE_URL:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not configured.",
        )

    return DATABASE_URL


@contextmanager
def get_connection():
    with psycopg.connect(require_database_url(), row_factory=dict_row) as connection:
        yield connection


def normalize_email(email: str) -> str:
    normalized = email.strip().lower()

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", normalized):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Enter a valid email address.",
        )

    return normalized


def user_from_row(row: dict) -> UserPublic:
    return UserPublic(
        id=str(row["id"]),
        username=row["username"],
        email=row["email"],
        created_at=row["created_at"],
    )


def asset_from_row(row: dict) -> AssetPublic:
    return AssetPublic(
        id=str(row["id"]),
        name=row["name"],
        serial_number=row["serial_number"],
        created_at=row["created_at"],
    )


def get_user_by_identifier(identifier: str) -> dict | None:
    normalized_identifier = identifier.strip().lower()

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, username, email, password_hash, created_at
                FROM users
                WHERE lower(username) = %s OR lower(email) = %s
                """,
                (normalized_identifier, normalized_identifier),
            )
            return cursor.fetchone()


def create_access_token(user: UserPublic) -> str:
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": user.id,
        "username": user.username,
        "email": user.email,
        "jti": generate_ulid(),
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
    }

    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    if not payload.get("sub") or not payload.get("jti"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return payload


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> UserPublic:
    payload = decode_token(token)

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT EXISTS(
                    SELECT 1 FROM revoked_tokens
                    WHERE jti = %s AND expires_at > now()
                ) AS revoked
                """,
                (payload["jti"],),
            )
            revoked_token = cursor.fetchone()

            if revoked_token and revoked_token["revoked"]:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token has been signed out.",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            cursor.execute(
                """
                SELECT id, username, email, created_at
                FROM users
                WHERE id = %s
                """,
                (payload["sub"],),
            )
            user = cursor.fetchone()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_from_row(user)


@app.get("/")
def read_root():
    return {"message": "Hello from Assets API", "version": APP_VERSION}


@app.get("/health", response_model=HealthResponse)
def health_check():
    if not DATABASE_URL:
        return {"status": "ok", "database": "not configured", "version": APP_VERSION}

    with psycopg.connect(DATABASE_URL, connect_timeout=3) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()

    return {"status": "ok", "database": "ok", "version": APP_VERSION}


@app.post("/auth/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def sign_up(user: UserCreate):
    email = normalize_email(user.email)
    username = user.username.strip()

    with get_connection() as connection:
        with connection.cursor() as cursor:
            try:
                cursor.execute(
                    """
                    INSERT INTO users (id, username, email, password_hash)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id, username, email, created_at
                    """,
                    (generate_ulid(), username, email, password_hash.hash(user.password)),
                )
            except psycopg.errors.UniqueViolation as exc:
                connection.rollback()
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="A user with that username or email already exists.",
                ) from exc

            created_user = user_from_row(cursor.fetchone())
        connection.commit()

    return {"access_token": create_access_token(created_user), "user": created_user}


@app.post("/auth/token", response_model=TokenResponse)
def sign_in(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = get_user_by_identifier(form_data.username)

    if not user or not password_hash.verify(form_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username, email, or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    public_user = user_from_row(user)
    return {"access_token": create_access_token(public_user), "user": public_user}


@app.post("/auth/signout", response_model=SignOutResponse)
def sign_out(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    token: Annotated[str, Depends(oauth2_scheme)],
):
    payload = decode_token(token)
    expires_at = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO revoked_tokens (jti, user_id, expires_at)
                VALUES (%s, %s, %s)
                ON CONFLICT (jti) DO NOTHING
                """,
                (payload["jti"], current_user.id, expires_at),
            )
        connection.commit()

    return {"status": "signed out"}


@app.get("/auth/me", response_model=UserPublic)
def read_current_user(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return current_user


@app.get("/users", response_model=list[UserPublic])
def list_users(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, username, email, created_at
                FROM users
                ORDER BY created_at DESC
                """
            )
            return [user_from_row(row) for row in cursor.fetchall()]


@app.get("/assets", response_model=list[AssetPublic])
def list_assets(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, name, serial_number, created_at
                FROM assets
                ORDER BY created_at DESC
                """
            )
            return [asset_from_row(row) for row in cursor.fetchall()]


@app.post("/assets", response_model=AssetPublic, status_code=status.HTTP_201_CREATED)
def create_asset(
    asset: AssetCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            try:
                cursor.execute(
                    """
                    INSERT INTO assets (id, name, serial_number)
                    VALUES (%s, %s, %s)
                    RETURNING id, name, serial_number, created_at
                    """,
                    (generate_ulid(), asset.name.strip(), asset.serial_number.strip()),
                )
            except psycopg.errors.UniqueViolation as exc:
                connection.rollback()
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="An asset with that serial number already exists.",
                ) from exc

            created_asset = asset_from_row(cursor.fetchone())
        connection.commit()

    return created_asset
