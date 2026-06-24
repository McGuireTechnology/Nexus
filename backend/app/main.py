import os
import re
from functools import lru_cache
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from collections.abc import Mapping
from pathlib import Path
from typing import Annotated, Any, Literal

import jwt
from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, Field
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from sqlmodel import Session, create_engine

from backend.app.ids import generate_ulid


def read_app_version() -> str:
    version_path = Path(__file__).resolve().parents[2] / "VERSION"

    if version_path.exists():
        return version_path.read_text(encoding="utf-8").strip()

    return os.getenv("APP_VERSION", "0.0.0")


def read_config_value(name: str) -> str:
    file_path = os.getenv(f"{name}_FILE", "").strip()
    if file_path:
        try:
            return Path(file_path).read_text(encoding="utf-8").strip()
        except OSError as exc:
            raise RuntimeError(f"Unable to read {name} from {name}_FILE path: {file_path}") from exc

    return os.getenv(name, "").strip()


def require_jwt_secret_key() -> str:
    value = read_config_value("JWT_SECRET_KEY")
    if not value:
        raise RuntimeError("JWT_SECRET_KEY is required.")
    if value == "change-me-in-production":
        raise RuntimeError("JWT_SECRET_KEY must not use the insecure placeholder value.")
    if len(value) < 32:
        raise RuntimeError("JWT_SECRET_KEY must be at least 32 characters long.")
    return value


DATABASE_URL = read_config_value("DATABASE_URL") or None
APP_VERSION = read_app_version()
JWT_SECRET_KEY = require_jwt_secret_key()
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
AUTH_COOKIE_NAME = os.getenv("AUTH_COOKIE_NAME", "nexus_access_token")
AUTH_COOKIE_SECURE = os.getenv("AUTH_COOKIE_SECURE", "false").strip().lower() in {
    "1",
    "true",
    "yes",
    "on",
}
AUTH_COOKIE_SAMESITE = os.getenv("AUTH_COOKIE_SAMESITE", "lax")

password_hash = PasswordHash((Argon2Hasher(),))
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token", auto_error=False)

app = FastAPI(
    title="Nexus API",
    version=APP_VERSION,
    description="Backend API for Nexus by McGuire Technology.",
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
    person_id: str | None = Field(default=None, max_length=26)


class UserPublic(BaseModel):
    id: str
    username: str
    email: str
    person_id: str | None = None
    created_at: datetime


class AssetModelCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    tracking_type: Literal["serialized", "countable"] = "serialized"


class AssetModelPublic(BaseModel):
    id: str
    name: str
    tracking_type: str
    created_at: datetime


class AssetCreate(BaseModel):
    model_id: str = Field(min_length=26, max_length=26)
    name: str = Field(min_length=1, max_length=120)
    serial_number: str | None = Field(default=None, max_length=120)
    quantity: int = Field(default=1, ge=1)


class AssetPublic(BaseModel):
    id: str
    model_id: str
    name: str
    serial_number: str | None = None
    quantity: int
    created_at: datetime


class AssetAssignmentCreate(BaseModel):
    asset_id: str = Field(min_length=26, max_length=26)
    person_id: str | None = Field(default=None, max_length=26)
    location_id: str | None = Field(default=None, max_length=26)
    start_date: date
    end_date: date | None = None


class AssetAssignmentPublic(BaseModel):
    id: str
    asset_id: str
    person_id: str | None = None
    location_id: str | None = None
    start_date: date
    end_date: date | None = None
    created_at: datetime


AssetCirculationType = Literal[
    "issued_to_person",
    "returned_from_person",
    "moved_to_location",
    "received_at_location",
    "location_confirmation",
]


class AssetCirculationCreate(BaseModel):
    asset_id: str = Field(min_length=26, max_length=26)
    circulation_type: AssetCirculationType
    person_id: str | None = Field(default=None, max_length=26)
    location_id: str | None = Field(default=None, max_length=26)
    occurred_at: datetime | None = None
    notes: str | None = Field(default=None, max_length=2000)


class AssetCirculationPublic(BaseModel):
    id: str
    asset_id: str
    circulation_type: str
    person_id: str | None = None
    location_id: str | None = None
    occurred_at: datetime
    notes: str | None = None
    created_at: datetime


AssetRepairStatus = Literal["open", "in_progress", "resolved", "cancelled"]
AssetRepairPriority = Literal["low", "normal", "high", "critical"]


class AssetRepairCreate(BaseModel):
    asset_id: str = Field(min_length=26, max_length=26)
    title: str = Field(min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    location_id: str | None = Field(default=None, max_length=26)
    status: AssetRepairStatus = "open"
    priority: AssetRepairPriority = "normal"
    reported_at: datetime | None = None
    resolved_at: datetime | None = None


class AssetRepairPublic(BaseModel):
    id: str
    asset_id: str
    title: str
    description: str | None = None
    location_id: str | None = None
    status: str
    priority: str
    reported_at: datetime
    resolved_at: datetime | None = None
    created_at: datetime


class PersonCreate(BaseModel):
    current_identity_id: str | None = Field(default=None, max_length=26)


class PersonPublic(BaseModel):
    id: str
    current_identity_id: str | None = None


class IdentityCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    last_name: str = Field(min_length=1, max_length=120)
    first_name: str = Field(min_length=1, max_length=120)
    middle_name: str | None = Field(default=None, max_length=120)


class IdentityPublic(BaseModel):
    id: str
    person_id: str
    last_name: str
    first_name: str
    middle_name: str | None = None


class SchoolCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class SchoolPublic(BaseModel):
    id: str
    name: str
    created_at: datetime


class SchoolYearCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    start: date
    end: date


class SchoolYearPublic(BaseModel):
    id: str
    name: str
    start: date
    end: date
    created_at: datetime


class SchoolCalendarCreate(BaseModel):
    school_id: str = Field(min_length=26, max_length=26)
    calendar_id: str = Field(min_length=26, max_length=26)
    name: str = Field(min_length=1, max_length=120)


class SchoolCalendarPublic(BaseModel):
    id: str
    school_id: str
    calendar_id: str
    name: str
    created_at: datetime


class SchoolEnrollmentCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    calendar_id: str = Field(min_length=26, max_length=26)


class SchoolEnrollmentPublic(BaseModel):
    id: str
    person_id: str
    calendar_id: str
    created_at: datetime


class LocationTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class LocationTypePublic(BaseModel):
    id: str
    name: str
    created_at: datetime


class LocationCreate(BaseModel):
    parent_id: str | None = Field(default=None, max_length=26)
    name: str = Field(min_length=1, max_length=120)
    type_id: str = Field(min_length=26, max_length=26)


class LocationPublic(BaseModel):
    id: str
    parent_id: str | None = None
    name: str
    type_id: str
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


@lru_cache(maxsize=1)
def get_engine():
    database_url = require_database_url()
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    return create_engine(database_url, pool_pre_ping=True)


@contextmanager
def get_session():
    with Session(get_engine()) as session:
        yield session


def fetch_one(session: Session, statement: str, params: tuple = ()) -> Any:
    return session.connection().exec_driver_sql(statement, params).mappings().first()


def fetch_all(session: Session, statement: str, params: tuple = ()) -> Any:
    return session.connection().exec_driver_sql(statement, params).mappings().all()


def execute_sql(session: Session, statement: str, params: tuple = ()):
    return session.connection().exec_driver_sql(statement, params)


def integrity_error_type(exc: IntegrityError) -> str:
    original_error = getattr(exc, "orig", None)
    return type(original_error).__name__ if original_error else ""


def raise_integrity_http_error(
    exc: IntegrityError,
    *,
    unique_message: str | None = None,
    foreign_key_message: str | None = None,
    check_message: str | None = None,
):
    error_type = integrity_error_type(exc)

    if error_type == "UniqueViolation" and unique_message:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=unique_message,
        ) from exc

    if error_type == "ForeignKeyViolation" and foreign_key_message:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=foreign_key_message,
        ) from exc

    if error_type == "CheckViolation" and check_message:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=check_message,
        ) from exc

    raise exc


def normalize_email(email: str) -> str:
    normalized = email.strip().lower()

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", normalized):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Enter a valid email address.",
        )

    return normalized


def user_from_row(row: Mapping[str, Any]) -> UserPublic:
    return UserPublic(
        id=str(row["id"]),
        username=row["username"],
        email=row["email"],
        person_id=str(row["person_id"]) if row["person_id"] else None,
        created_at=row["created_at"],
    )


def asset_model_from_row(row: Mapping[str, Any]) -> AssetModelPublic:
    return AssetModelPublic(
        id=str(row["id"]),
        name=row["name"],
        tracking_type=row["tracking_type"],
        created_at=row["created_at"],
    )


def asset_from_row(row: Mapping[str, Any]) -> AssetPublic:
    return AssetPublic(
        id=str(row["id"]),
        model_id=str(row["model_id"]),
        name=row["name"],
        serial_number=row["serial_number"],
        quantity=row["quantity"],
        created_at=row["created_at"],
    )


def asset_assignment_from_row(row: Mapping[str, Any]) -> AssetAssignmentPublic:
    return AssetAssignmentPublic(
        id=str(row["id"]),
        asset_id=str(row["asset_id"]),
        person_id=str(row["person_id"]) if row["person_id"] else None,
        location_id=str(row["location_id"]) if row["location_id"] else None,
        start_date=row["start_date"],
        end_date=row["end_date"],
        created_at=row["created_at"],
    )


def asset_circulation_from_row(row: Mapping[str, Any]) -> AssetCirculationPublic:
    return AssetCirculationPublic(
        id=str(row["id"]),
        asset_id=str(row["asset_id"]),
        circulation_type=row["circulation_type"],
        person_id=str(row["person_id"]) if row["person_id"] else None,
        location_id=str(row["location_id"]) if row["location_id"] else None,
        occurred_at=row["occurred_at"],
        notes=row["notes"],
        created_at=row["created_at"],
    )


def asset_repair_from_row(row: Mapping[str, Any]) -> AssetRepairPublic:
    return AssetRepairPublic(
        id=str(row["id"]),
        asset_id=str(row["asset_id"]),
        title=row["title"],
        description=row["description"],
        location_id=str(row["location_id"]) if row["location_id"] else None,
        status=row["status"],
        priority=row["priority"],
        reported_at=row["reported_at"],
        resolved_at=row["resolved_at"],
        created_at=row["created_at"],
    )


def person_from_row(row: Mapping[str, Any]) -> PersonPublic:
    return PersonPublic(
        id=str(row["id"]),
        current_identity_id=str(row["current_identity_id"]) if row["current_identity_id"] else None,
    )


def identity_from_row(row: Mapping[str, Any]) -> IdentityPublic:
    return IdentityPublic(
        id=str(row["id"]),
        person_id=str(row["person_id"]),
        last_name=row["last_name"],
        first_name=row["first_name"],
        middle_name=row["middle_name"],
    )


def school_from_row(row: Mapping[str, Any]) -> SchoolPublic:
    return SchoolPublic(
        id=str(row["id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def school_year_from_row(row: Mapping[str, Any]) -> SchoolYearPublic:
    return SchoolYearPublic(
        id=str(row["id"]),
        name=row["name"],
        start=row["start_date"],
        end=row["end_date"],
        created_at=row["created_at"],
    )


def school_calendar_from_row(row: Mapping[str, Any]) -> SchoolCalendarPublic:
    return SchoolCalendarPublic(
        id=str(row["id"]),
        school_id=str(row["school_id"]),
        calendar_id=str(row["calendar_id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def school_enrollment_from_row(row: Mapping[str, Any]) -> SchoolEnrollmentPublic:
    return SchoolEnrollmentPublic(
        id=str(row["id"]),
        person_id=str(row["person_id"]),
        calendar_id=str(row["calendar_id"]),
        created_at=row["created_at"],
    )


def location_type_from_row(row: Mapping[str, Any]) -> LocationTypePublic:
    return LocationTypePublic(
        id=str(row["id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def location_from_row(row: Mapping[str, Any]) -> LocationPublic:
    return LocationPublic(
        id=str(row["id"]),
        parent_id=str(row["parent_id"]) if row["parent_id"] else None,
        name=row["name"],
        type_id=str(row["type_id"]),
        created_at=row["created_at"],
    )


def get_user_by_identifier(identifier: str) -> Mapping[str, Any] | None:
    normalized_identifier = identifier.strip().lower()

    with get_session() as session:
        return fetch_one(
            session,
            """
            SELECT id, username, email, person_id, password_hash, created_at
            FROM users
            WHERE lower(username) = %s OR lower(email) = %s
            """,
            (normalized_identifier, normalized_identifier),
        )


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


def set_auth_cookie(response: Response, access_token: str):
    response.set_cookie(
        key=AUTH_COOKIE_NAME,
        value=access_token,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        httponly=True,
        secure=AUTH_COOKIE_SECURE,
        samesite=AUTH_COOKIE_SAMESITE,
        path="/",
    )


def clear_auth_cookie(response: Response):
    response.delete_cookie(
        key=AUTH_COOKIE_NAME,
        httponly=True,
        secure=AUTH_COOKIE_SECURE,
        samesite=AUTH_COOKIE_SAMESITE,
        path="/",
    )


def resolve_token(
    bearer_token: str | None,
    request: Request,
) -> str:
    token = (bearer_token or request.cookies.get(AUTH_COOKIE_NAME, "")).strip()
    if token.lower().startswith("bearer "):
        token = token.split(" ", 1)[1].strip()

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return token


def get_current_user(
    request: Request,
    bearer_token: Annotated[str | None, Depends(oauth2_scheme)],
) -> UserPublic:
    token = resolve_token(bearer_token, request)
    payload = decode_token(token)

    with get_session() as session:
        revoked_token = fetch_one(
            session,
            """
            SELECT EXISTS(
                SELECT 1 FROM revoked_tokens
                WHERE jti = %s AND expires_at > now()
            ) AS revoked
            """,
            (payload["jti"],),
        )

        if revoked_token and revoked_token["revoked"]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has been signed out.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user = fetch_one(
            session,
            """
            SELECT id, username, email, person_id, created_at
            FROM users
            WHERE id = %s
            """,
            (payload["sub"],),
        )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_from_row(user)


@app.get("/")
def read_root():
    return {"message": "Hello from Nexus API", "version": APP_VERSION}


@app.get("/health", response_model=HealthResponse)
def health_check():
    if not DATABASE_URL:
        return {"status": "ok", "database": "not configured", "version": APP_VERSION}

    with get_session() as session:
        execute_sql(session, "SELECT 1")

    return {"status": "ok", "database": "ok", "version": APP_VERSION}


@app.post("/auth/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def sign_up(user: UserCreate, response: Response):
    email = normalize_email(user.email)
    username = user.username.strip()

    with get_session() as session:
        created_user = None
        created_user_row = None
        try:
            created_user_row = fetch_one(
                session,
                """
                INSERT INTO users (id, username, email, password_hash, person_id)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, username, email, person_id, created_at
                """,
                (
                    generate_ulid(),
                    username,
                    email,
                    password_hash.hash(user.password),
                    user.person_id,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A user with that username or email already exists.",
                foreign_key_message="Person does not exist.",
            )

        assert created_user_row is not None
        created_user = user_from_row(created_user_row)

    access_token = create_access_token(created_user)
    set_auth_cookie(response, access_token)
    return {"access_token": access_token, "user": created_user}


@app.post("/auth/token", response_model=TokenResponse)
def sign_in(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    response: Response,
):
    user = get_user_by_identifier(form_data.username)

    if not user or not password_hash.verify(form_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username, email, or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    public_user = user_from_row(user)
    access_token = create_access_token(public_user)
    set_auth_cookie(response, access_token)
    return {"access_token": access_token, "user": public_user}


@app.post("/auth/signout", response_model=SignOutResponse)
def sign_out(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    request: Request,
    response: Response,
    bearer_token: Annotated[str | None, Depends(oauth2_scheme)],
):
    token = resolve_token(bearer_token, request)
    payload = decode_token(token)
    expires_at = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)

    with get_session() as session:
        execute_sql(
            session,
            """
            INSERT INTO revoked_tokens (jti, user_id, expires_at)
            VALUES (%s, %s, %s)
            ON CONFLICT (jti) DO NOTHING
            """,
            (payload["jti"], current_user.id, expires_at),
        )
        session.commit()

    clear_auth_cookie(response)
    return {"status": "signed out"}


@app.get("/auth/me", response_model=UserPublic)
def read_current_user(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return current_user


@app.get("/users", response_model=list[UserPublic])
def list_users(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [user_from_row(row) for row in fetch_all(
            session,
            """
            SELECT id, username, email, person_id, created_at
            FROM users
            ORDER BY created_at DESC
            """
        )]


@app.get("/asset-models", response_model=list[AssetModelPublic])
def list_asset_models(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            asset_model_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, name, tracking_type, created_at
                FROM asset_models
                ORDER BY name ASC
                """
            )
        ]


@app.post("/asset-models", response_model=AssetModelPublic, status_code=status.HTTP_201_CREATED)
def create_asset_model(
    asset_model: AssetModelCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        created_asset_model = None
        created_asset_model_row = None
        try:
            created_asset_model_row = fetch_one(
                session,
                """
                INSERT INTO asset_models (id, name, tracking_type)
                VALUES (%s, %s, %s)
                RETURNING id, name, tracking_type, created_at
                """,
                (generate_ulid(), asset_model.name.strip(), asset_model.tracking_type),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset model with that name already exists.",
            )

        assert created_asset_model_row is not None
        created_asset_model = asset_model_from_row(created_asset_model_row)

    return created_asset_model


@app.get("/assets", response_model=list[AssetPublic])
def list_assets(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            asset_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, model_id, name, serial_number, quantity, created_at
                FROM assets
                ORDER BY created_at DESC
                """
            )
        ]


@app.post("/assets", response_model=AssetPublic, status_code=status.HTTP_201_CREATED)
def create_asset(
    asset: AssetCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        asset_model = fetch_one(
            session,
            """
            SELECT tracking_type
            FROM asset_models
            WHERE id = %s
            """,
            (asset.model_id,),
        )

        if not asset_model:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Asset model does not exist.",
            )

        serial_number = asset.serial_number.strip() if asset.serial_number else None
        quantity = asset.quantity

        if asset_model["tracking_type"] == "serialized":
            if not serial_number:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Serialized assets require a serial number.",
                )
            quantity = 1
        else:
            serial_number = None

        created_asset_row = None
        try:
            created_asset_row = fetch_one(
                session,
                """
                INSERT INTO assets (id, model_id, name, serial_number, quantity)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, model_id, name, serial_number, quantity, created_at
                """,
                (
                    generate_ulid(),
                    asset.model_id,
                    asset.name.strip(),
                    serial_number,
                    quantity,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset with that serial number already exists.",
                foreign_key_message="Asset model does not exist.",
            )

        assert created_asset_row is not None
        created_asset = asset_from_row(created_asset_row)

    return created_asset


@app.get("/asset-assignments", response_model=list[AssetAssignmentPublic])
def list_asset_assignments(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            asset_assignment_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, asset_id, person_id, location_id, start_date, end_date, created_at
                FROM asset_assignments
                ORDER BY start_date DESC, created_at DESC
                """
            )
        ]


@app.post(
    "/asset-assignments",
    response_model=AssetAssignmentPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_asset_assignment(
    assignment: AssetAssignmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    if bool(assignment.person_id) == bool(assignment.location_id):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Assignment requires exactly one person or location.",
        )

    if assignment.end_date and assignment.end_date < assignment.start_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End date must be on or after start date.",
        )

    with get_session() as session:
        created_assignment_row = None
        try:
            created_assignment_row = fetch_one(
                session,
                """
                INSERT INTO asset_assignments (
                    id, asset_id, person_id, location_id, start_date, end_date
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, asset_id, person_id, location_id, start_date, end_date, created_at
                """,
                (
                    generate_ulid(),
                    assignment.asset_id,
                    assignment.person_id,
                    assignment.location_id,
                    assignment.start_date,
                    assignment.end_date,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Asset, person, or location does not exist.",
                check_message="Assignment requires one owner and a valid date range.",
            )

        assert created_assignment_row is not None
        created_assignment = asset_assignment_from_row(created_assignment_row)

    return created_assignment


@app.get("/asset-circulations", response_model=list[AssetCirculationPublic])
def list_asset_circulations(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            asset_circulation_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT
                    id,
                    asset_id,
                    circulation_type,
                    person_id,
                    location_id,
                    occurred_at,
                    notes,
                    created_at
                FROM asset_circulations
                ORDER BY occurred_at DESC, created_at DESC
                """,
            )
        ]


@app.post(
    "/asset-circulations",
    response_model=AssetCirculationPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_asset_circulation(
    circulation: AssetCirculationCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    person_required = circulation.circulation_type in {
        "issued_to_person",
        "returned_from_person",
    }
    location_required = circulation.circulation_type in {
        "moved_to_location",
        "received_at_location",
        "location_confirmation",
    }

    if person_required and not circulation.person_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="This circulation type requires a person.",
        )

    if location_required and not circulation.location_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="This circulation type requires a location.",
        )

    occurred_at = circulation.occurred_at or datetime.now(timezone.utc)

    with get_session() as session:
        created_circulation_row = None
        try:
            created_circulation_row = fetch_one(
                session,
                """
                INSERT INTO asset_circulations (
                    id,
                    asset_id,
                    circulation_type,
                    person_id,
                    location_id,
                    occurred_at,
                    notes
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING
                    id,
                    asset_id,
                    circulation_type,
                    person_id,
                    location_id,
                    occurred_at,
                    notes,
                    created_at
                """,
                (
                    generate_ulid(),
                    circulation.asset_id,
                    circulation.circulation_type,
                    circulation.person_id,
                    circulation.location_id,
                    occurred_at,
                    circulation.notes.strip() if circulation.notes else None,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Asset, person, or location does not exist.",
                check_message="Circulation type is not supported.",
            )

        assert created_circulation_row is not None
        created_circulation = asset_circulation_from_row(created_circulation_row)

    return created_circulation


@app.get("/asset-repairs", response_model=list[AssetRepairPublic])
def list_asset_repairs(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            asset_repair_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT
                    id,
                    asset_id,
                    title,
                    description,
                    location_id,
                    status,
                    priority,
                    reported_at,
                    resolved_at,
                    created_at
                FROM asset_repairs
                ORDER BY reported_at DESC, created_at DESC
                """,
            )
        ]


@app.post("/asset-repairs", response_model=AssetRepairPublic, status_code=status.HTTP_201_CREATED)
def create_asset_repair(
    repair: AssetRepairCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    reported_at = repair.reported_at or datetime.now(timezone.utc)
    resolved_at = repair.resolved_at

    if resolved_at and resolved_at < reported_at:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Resolved time must be at or after reported time.",
        )

    if repair.status == "resolved" and not resolved_at:
        resolved_at = datetime.now(timezone.utc)

    if resolved_at and repair.status != "resolved":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Resolved time requires status resolved.",
        )

    with get_session() as session:
        created_repair_row = None
        try:
            created_repair_row = fetch_one(
                session,
                """
                INSERT INTO asset_repairs (
                    id,
                    asset_id,
                    title,
                    description,
                    location_id,
                    status,
                    priority,
                    reported_at,
                    resolved_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING
                    id,
                    asset_id,
                    title,
                    description,
                    location_id,
                    status,
                    priority,
                    reported_at,
                    resolved_at,
                    created_at
                """,
                (
                    generate_ulid(),
                    repair.asset_id,
                    repair.title.strip(),
                    repair.description.strip() if repair.description else None,
                    repair.location_id,
                    repair.status,
                    repair.priority,
                    reported_at,
                    resolved_at,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Asset or location does not exist.",
                check_message="Repair values are invalid.",
            )

        assert created_repair_row is not None
        created_repair = asset_repair_from_row(created_repair_row)

    return created_repair


@app.get("/persons", response_model=list[PersonPublic])
def list_persons(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            person_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, current_identity_id
                FROM persons
                ORDER BY created_at DESC
                """
            )
        ]


@app.post("/persons", response_model=PersonPublic, status_code=status.HTTP_201_CREATED)
def create_person(
    person: PersonCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        created_person_row = None
        try:
            created_person_row = fetch_one(
                session,
                """
                INSERT INTO persons (id, current_identity_id)
                VALUES (%s, %s)
                RETURNING id, current_identity_id
                """,
                (generate_ulid(), person.current_identity_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Current identity does not exist.",
            )

        assert created_person_row is not None
        created_person = person_from_row(created_person_row)

    return created_person


@app.get("/identities", response_model=list[IdentityPublic])
def list_identities(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            identity_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, person_id, last_name, first_name, middle_name
                FROM identities
                ORDER BY created_at DESC
                """
            )
        ]


@app.post("/identities", response_model=IdentityPublic, status_code=status.HTTP_201_CREATED)
def create_identity(
    identity: IdentityCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    identity_id = generate_ulid()

    with get_session() as session:
        created_identity_row = None
        try:
            created_identity_row = fetch_one(
                session,
                """
                INSERT INTO identities (id, person_id, last_name, first_name, middle_name)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, person_id, last_name, first_name, middle_name
                """,
                (
                    identity_id,
                    identity.person_id,
                    identity.last_name.strip(),
                    identity.first_name.strip(),
                    identity.middle_name.strip() if identity.middle_name else None,
                ),
            )
            execute_sql(
                session,
                """
                UPDATE persons
                SET current_identity_id = %s, updated_at = now()
                WHERE id = %s AND current_identity_id IS NULL
                """,
                (identity_id, identity.person_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Person does not exist.",
            )

        assert created_identity_row is not None
        created_identity = identity_from_row(created_identity_row)

    return created_identity


@app.get("/schools", response_model=list[SchoolPublic])
def list_schools(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            school_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, name, created_at
                FROM schools
                ORDER BY name ASC
                """
            )
        ]


@app.post("/schools", response_model=SchoolPublic, status_code=status.HTTP_201_CREATED)
def create_school(
    school: SchoolCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        created_school_row = None
        try:
            created_school_row = fetch_one(
                session,
                """
                INSERT INTO schools (id, name)
                VALUES (%s, %s)
                RETURNING id, name, created_at
                """,
                (generate_ulid(), school.name.strip()),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A school with that name already exists.",
            )

        assert created_school_row is not None
        created_school = school_from_row(created_school_row)

    return created_school


@app.get("/school-years", response_model=list[SchoolYearPublic])
def list_school_years(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            school_year_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, name, start_date, end_date, created_at
                FROM school_years
                ORDER BY start_date DESC, name ASC
                """
            )
        ]


@app.post("/school-years", response_model=SchoolYearPublic, status_code=status.HTTP_201_CREATED)
def create_school_year(
    school_year: SchoolYearCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    if school_year.end < school_year.start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End date must be on or after start date.",
        )

    with get_session() as session:
        created_school_year_row = None
        try:
            created_school_year_row = fetch_one(
                session,
                """
                INSERT INTO school_years (id, name, start_date, end_date)
                VALUES (%s, %s, %s, %s)
                RETURNING id, name, start_date, end_date, created_at
                """,
                (
                    generate_ulid(),
                    school_year.name.strip(),
                    school_year.start,
                    school_year.end,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A school year with that name already exists.",
                check_message="End date must be on or after start date.",
            )

        assert created_school_year_row is not None
        created_school_year = school_year_from_row(created_school_year_row)

    return created_school_year


@app.get("/school-calendars", response_model=list[SchoolCalendarPublic])
def list_school_calendars(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            school_calendar_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, school_id, calendar_id, name, created_at
                FROM school_calendars
                ORDER BY name ASC
                """
            )
        ]


@app.post(
    "/school-calendars",
    response_model=SchoolCalendarPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_school_calendar(
    school_calendar: SchoolCalendarCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        created_school_calendar_row = None
        try:
            created_school_calendar_row = fetch_one(
                session,
                """
                INSERT INTO school_calendars (id, school_id, calendar_id, name)
                VALUES (%s, %s, %s, %s)
                RETURNING id, school_id, calendar_id, name, created_at
                """,
                (
                    generate_ulid(),
                    school_calendar.school_id,
                    school_calendar.calendar_id,
                    school_calendar.name.strip(),
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="School or school year does not exist.",
            )

        assert created_school_calendar_row is not None
        created_school_calendar = school_calendar_from_row(created_school_calendar_row)

    return created_school_calendar


@app.get("/school-enrollments", response_model=list[SchoolEnrollmentPublic])
def list_school_enrollments(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            school_enrollment_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, person_id, calendar_id, created_at
                FROM school_enrollments
                ORDER BY created_at DESC
                """
            )
        ]


@app.post(
    "/school-enrollments",
    response_model=SchoolEnrollmentPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_school_enrollment(
    school_enrollment: SchoolEnrollmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        created_school_enrollment_row = None
        try:
            created_school_enrollment_row = fetch_one(
                session,
                """
                INSERT INTO school_enrollments (id, person_id, calendar_id)
                VALUES (%s, %s, %s)
                RETURNING id, person_id, calendar_id, created_at
                """,
                (
                    generate_ulid(),
                    school_enrollment.person_id,
                    school_enrollment.calendar_id,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Person or school calendar does not exist.",
            )

        assert created_school_enrollment_row is not None
        created_school_enrollment = school_enrollment_from_row(created_school_enrollment_row)

    return created_school_enrollment


@app.get("/location-types", response_model=list[LocationTypePublic])
def list_location_types(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            location_type_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, name, created_at
                FROM location_types
                ORDER BY name ASC
                """
            )
        ]


@app.post(
    "/location-types",
    response_model=LocationTypePublic,
    status_code=status.HTTP_201_CREATED,
)
def create_location_type(
    location_type: LocationTypeCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        created_location_type_row = None
        try:
            created_location_type_row = fetch_one(
                session,
                """
                INSERT INTO location_types (id, name)
                VALUES (%s, %s)
                RETURNING id, name, created_at
                """,
                (generate_ulid(), location_type.name.strip()),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A location type with that name already exists.",
            )

        assert created_location_type_row is not None
        created_location_type = location_type_from_row(created_location_type_row)

    return created_location_type


@app.get("/locations", response_model=list[LocationPublic])
def list_locations(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        return [
            location_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, parent_id, name, type_id, created_at
                FROM locations
                ORDER BY name ASC
                """
            )
        ]


@app.post("/locations", response_model=LocationPublic, status_code=status.HTTP_201_CREATED)
def create_location(
    location: LocationCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        created_location_row = None
        try:
            created_location_row = fetch_one(
                session,
                """
                INSERT INTO locations (id, parent_id, name, type_id)
                VALUES (%s, %s, %s, %s)
                RETURNING id, parent_id, name, type_id, created_at
                """,
                (
                    generate_ulid(),
                    location.parent_id,
                    location.name.strip(),
                    location.type_id,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Parent location or location type does not exist.",
            )

        assert created_location_row is not None
        created_location = location_from_row(created_location_row)

    return created_location
