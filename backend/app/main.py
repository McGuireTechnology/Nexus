import os
import re
from functools import lru_cache
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from collections.abc import Mapping
from pathlib import Path
from typing import Annotated, Any, Literal, cast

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
AUTH_COOKIE_SAMESITE = cast(
    Literal["lax", "strict", "none"],
    (
        os.getenv("AUTH_COOKIE_SAMESITE", "lax").strip().lower()
        if os.getenv("AUTH_COOKIE_SAMESITE", "lax").strip().lower() in {"lax", "strict", "none"}
        else "lax"
    ),
)

TENANT_ADMINS_GROUP_NAME = "Tenant Admins"
TENANT_USERS_GROUP_NAME = "Tenant Users"
ROOT_TENANT_ID = "00000000000000000000000000"
ROOT_TENANT_NAME = "Root Tenant"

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
    tenant_id: str
    person_id: str | None = None
    created_at: datetime


class UserGroupCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class UserGroupPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    created_at: datetime


class UserGroupMembershipCreate(BaseModel):
    user_id: str = Field(min_length=26, max_length=26)
    user_group_id: str = Field(min_length=26, max_length=26)


class UserGroupMembershipPublic(BaseModel):
    id: str
    tenant_id: str
    user_id: str
    user_group_id: str
    created_at: datetime


class TenantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class TenantPublic(BaseModel):
    id: str
    name: str
    tenant_admin_group_id: str
    tenant_users_group_id: str
    created_at: datetime


class TenantScopeOption(BaseModel):
    id: str
    name: str


class TenantScopePublic(BaseModel):
    tenants: list[TenantScopeOption]
    can_select_all: bool


class AssetManufacturerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class AssetManufacturerPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    created_at: datetime


class AssetTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    end_of_support_label: str | None = Field(default=None, max_length=120)


class AssetTypePublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    end_of_support_label: str | None = None
    created_at: datetime


class AssetModelCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    tracking_type: Literal["serialized", "countable"] = "serialized"
    asset_type_id: str = Field(min_length=26, max_length=26)
    manufacturer_id: str = Field(min_length=26, max_length=26)
    end_of_support: date | None = None


class AssetModelPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    tracking_type: str
    asset_type_id: str
    manufacturer_id: str
    end_of_support: date | None = None
    created_at: datetime


class AssetCreate(BaseModel):
    model_id: str = Field(min_length=26, max_length=26)
    name: str = Field(min_length=1, max_length=120)
    serial_number: str | None = Field(default=None, max_length=120)
    quantity: int = Field(default=1, ge=1)


class AssetPublic(BaseModel):
    id: str
    tenant_id: str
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
    tenant_id: str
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
    tenant_id: str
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
    tenant_id: str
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
    tenant_id: str
    current_identity_id: str | None = None


class IdentityCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    last_name: str = Field(min_length=1, max_length=120)
    first_name: str = Field(min_length=1, max_length=120)
    middle_name: str | None = Field(default=None, max_length=120)


class IdentityPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    last_name: str
    first_name: str
    middle_name: str | None = None


class SchoolCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class SchoolPublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    created_at: datetime


class SchoolYearCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    start: date
    end: date


class SchoolYearPublic(BaseModel):
    id: str
    tenant_id: str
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
    tenant_id: str
    school_id: str
    calendar_id: str
    name: str
    created_at: datetime


class SchoolEnrollmentCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    calendar_id: str = Field(min_length=26, max_length=26)


class SchoolEnrollmentPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    calendar_id: str
    created_at: datetime


class SchoolEmploymentCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    start_date: date
    end_date: date | None = None


class SchoolEmploymentPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    start_date: date
    end_date: date | None = None
    created_at: datetime


class SchoolEmploymentAssignmentCreate(BaseModel):
    person_id: str = Field(min_length=26, max_length=26)
    school_id: str = Field(min_length=26, max_length=26)
    start_date: date
    end_date: date | None = None


class SchoolEmploymentAssignmentPublic(BaseModel):
    id: str
    tenant_id: str
    person_id: str
    school_id: str
    start_date: date
    end_date: date | None = None
    created_at: datetime


class LocationTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class LocationTypePublic(BaseModel):
    id: str
    tenant_id: str
    name: str
    created_at: datetime


class LocationCreate(BaseModel):
    parent_id: str | None = Field(default=None, max_length=26)
    name: str = Field(min_length=1, max_length=120)
    type_id: str = Field(min_length=26, max_length=26)


class LocationPublic(BaseModel):
    id: str
    tenant_id: str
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


def ensure_tenant_record_exists(
    session: Session,
    *,
    table: str,
    record_id: str | None,
    tenant_id: str,
    missing_message: str,
    include_root_shared: bool = False,
) -> None:
    if not record_id:
        return

    if include_root_shared:
        row = fetch_one(
            session,
            f"SELECT id FROM {table} WHERE id = %s AND tenant_id = ANY(%s)",
            (record_id, [tenant_id, ROOT_TENANT_ID]),
        )
    else:
        row = fetch_one(
            session,
            f"SELECT id FROM {table} WHERE id = %s AND tenant_id = %s",
            (record_id, tenant_id),
        )

    if not row:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=missing_message,
        )


def ensure_tenant_default_groups(session: Session, tenant_id: str) -> tuple[str, str]:
    tenant_admin_group = fetch_one(
        session,
        """
        SELECT id
        FROM user_groups
        WHERE tenant_id = %s AND name = %s
        """,
        (tenant_id, TENANT_ADMINS_GROUP_NAME),
    )

    if not tenant_admin_group:
        tenant_admin_group = fetch_one(
            session,
            """
            INSERT INTO user_groups (id, tenant_id, name)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (generate_ulid(), tenant_id, TENANT_ADMINS_GROUP_NAME),
        )

    tenant_users_group = fetch_one(
        session,
        """
        SELECT id
        FROM user_groups
        WHERE tenant_id = %s AND name = %s
        """,
        (tenant_id, TENANT_USERS_GROUP_NAME),
    )

    if not tenant_users_group:
        tenant_users_group = fetch_one(
            session,
            """
            INSERT INTO user_groups (id, tenant_id, name)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (generate_ulid(), tenant_id, TENANT_USERS_GROUP_NAME),
        )

    assert tenant_admin_group is not None
    assert tenant_users_group is not None

    execute_sql(
        session,
        """
        UPDATE tenants
        SET tenant_admin_group_id = %s,
            tenant_users_group_id = %s,
            updated_at = now()
        WHERE id = %s
        """,
        (tenant_admin_group["id"], tenant_users_group["id"], tenant_id),
    )

    return str(tenant_admin_group["id"]), str(tenant_users_group["id"])


def ensure_user_membership(
    session: Session,
    *,
    tenant_id: str,
    user_id: str,
    user_group_id: str,
) -> None:
    execute_sql(
        session,
        """
        INSERT INTO user_group_memberships (id, tenant_id, user_id, user_group_id)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (tenant_id, user_group_id, user_id) DO NOTHING
        """,
        (generate_ulid(), tenant_id, user_id, user_group_id),
    )


def resolve_accessible_tenant_ids(session: Session, current_user: UserPublic) -> list[str]:
    root_membership = fetch_one(
        session,
        """
        SELECT EXISTS(
            SELECT 1
            FROM user_group_memberships m
            JOIN user_groups g
                ON g.id = m.user_group_id
               AND g.tenant_id = m.tenant_id
            WHERE m.user_id = %s
              AND m.tenant_id = %s
              AND g.name IN (%s, %s)
        ) AS is_root_member
        """,
        (
            current_user.id,
            ROOT_TENANT_ID,
            TENANT_ADMINS_GROUP_NAME,
            TENANT_USERS_GROUP_NAME,
        ),
    )

    if root_membership and root_membership["is_root_member"]:
        rows = fetch_all(
            session,
            """
            SELECT id
            FROM tenants
            ORDER BY created_at DESC
            """,
        )
        return [str(row["id"]) for row in rows]

    membership_rows = fetch_all(
        session,
        """
        SELECT DISTINCT m.tenant_id
        FROM user_group_memberships m
        JOIN user_groups g
            ON g.id = m.user_group_id
           AND g.tenant_id = m.tenant_id
        WHERE m.user_id = %s
          AND g.name IN (%s, %s)
        """,
        (current_user.id, TENANT_ADMINS_GROUP_NAME, TENANT_USERS_GROUP_NAME),
    )

    tenant_ids = [str(row["tenant_id"]) for row in membership_rows]

    if current_user.tenant_id not in tenant_ids:
        tenant_ids.append(current_user.tenant_id)

    return tenant_ids


def resolve_tenant_scope_ids(
    session: Session,
    request: Request,
    current_user: UserPublic,
) -> list[str]:
    accessible_tenant_ids = resolve_accessible_tenant_ids(session, current_user)

    if not accessible_tenant_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tenant access is configured for this user.",
        )

    requested_scope = request.headers.get("X-Tenant-Filter", "").strip()

    if not requested_scope:
        if current_user.tenant_id in accessible_tenant_ids:
            return [current_user.tenant_id]

        return [accessible_tenant_ids[0]]

    if requested_scope.lower() == "all":
        if len(accessible_tenant_ids) < 2:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="All-tenant scope requires access to multiple tenants.",
            )

        return accessible_tenant_ids

    if requested_scope not in accessible_tenant_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Requested tenant filter is not allowed.",
        )

    return [requested_scope]


def resolve_object_tenant_scope_ids(
    session: Session,
    request: Request,
    current_user: UserPublic,
) -> list[str]:
    tenant_scope_ids = resolve_tenant_scope_ids(session, request, current_user)

    if ROOT_TENANT_ID not in tenant_scope_ids:
        return [*tenant_scope_ids, ROOT_TENANT_ID]

    return tenant_scope_ids


def resolve_tenant_write_id(
    session: Session,
    request: Request,
    current_user: UserPublic,
) -> str:
    tenant_scope_ids = resolve_tenant_scope_ids(session, request, current_user)

    if len(tenant_scope_ids) != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Select a specific tenant filter before creating records.",
        )

    return tenant_scope_ids[0]


def ensure_tenant_admin_access(
    session: Session,
    *,
    current_user: UserPublic,
    tenant_id: str,
) -> None:
    root_admin_membership = fetch_one(
        session,
        """
        SELECT EXISTS(
            SELECT 1
            FROM user_group_memberships m
            JOIN user_groups g
              ON g.id = m.user_group_id
             AND g.tenant_id = m.tenant_id
            WHERE m.user_id = %s
              AND m.tenant_id = %s
              AND g.name = %s
        ) AS is_root_admin
        """,
        (current_user.id, ROOT_TENANT_ID, TENANT_ADMINS_GROUP_NAME),
    )

    if root_admin_membership and root_admin_membership["is_root_admin"]:
        return

    tenant_row = fetch_one(
        session,
        """
        SELECT tenant_admin_group_id
        FROM tenants
        WHERE id = %s
        """,
        (tenant_id,),
    )

    if not tenant_row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant does not exist.",
        )

    tenant_admin_membership = fetch_one(
        session,
        """
        SELECT EXISTS(
            SELECT 1
            FROM user_group_memberships
            WHERE tenant_id = %s
              AND user_id = %s
              AND user_group_id = %s
        ) AS is_tenant_admin
        """,
        (tenant_id, current_user.id, tenant_row["tenant_admin_group_id"]),
    )

    if not tenant_admin_membership or not tenant_admin_membership["is_tenant_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant admin access is required for the selected tenant.",
        )


def user_from_row(row: Mapping[str, Any]) -> UserPublic:
    return UserPublic(
        id=str(row["id"]),
        username=row["username"],
        email=row["email"],
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]) if row["person_id"] else None,
        created_at=row["created_at"],
    )


def user_group_from_row(row: Mapping[str, Any]) -> UserGroupPublic:
    return UserGroupPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def user_group_membership_from_row(row: Mapping[str, Any]) -> UserGroupMembershipPublic:
    return UserGroupMembershipPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        user_id=str(row["user_id"]),
        user_group_id=str(row["user_group_id"]),
        created_at=row["created_at"],
    )


def tenant_from_row(row: Mapping[str, Any]) -> TenantPublic:
    return TenantPublic(
        id=str(row["id"]),
        name=row["name"],
        tenant_admin_group_id=str(row["tenant_admin_group_id"]),
        tenant_users_group_id=str(row["tenant_users_group_id"]),
        created_at=row["created_at"],
    )


def asset_manufacturer_from_row(row: Mapping[str, Any]) -> AssetManufacturerPublic:
    return AssetManufacturerPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def asset_type_from_row(row: Mapping[str, Any]) -> AssetTypePublic:
    return AssetTypePublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        end_of_support_label=row["end_of_support_label"],
        created_at=row["created_at"],
    )


def asset_model_from_row(row: Mapping[str, Any]) -> AssetModelPublic:
    return AssetModelPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        tracking_type=row["tracking_type"],
        asset_type_id=str(row["asset_type_id"]),
        manufacturer_id=str(row["manufacturer_id"]),
        end_of_support=row["end_of_support"],
        created_at=row["created_at"],
    )


def asset_from_row(row: Mapping[str, Any]) -> AssetPublic:
    return AssetPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        model_id=str(row["model_id"]),
        name=row["name"],
        serial_number=row["serial_number"],
        quantity=row["quantity"],
        created_at=row["created_at"],
    )


def asset_assignment_from_row(row: Mapping[str, Any]) -> AssetAssignmentPublic:
    return AssetAssignmentPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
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
        tenant_id=str(row["tenant_id"]),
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
        tenant_id=str(row["tenant_id"]),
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
        tenant_id=str(row["tenant_id"]),
        current_identity_id=str(row["current_identity_id"]) if row["current_identity_id"] else None,
    )


def identity_from_row(row: Mapping[str, Any]) -> IdentityPublic:
    return IdentityPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]),
        last_name=row["last_name"],
        first_name=row["first_name"],
        middle_name=row["middle_name"],
    )


def school_from_row(row: Mapping[str, Any]) -> SchoolPublic:
    return SchoolPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def school_year_from_row(row: Mapping[str, Any]) -> SchoolYearPublic:
    return SchoolYearPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        start=row["start_date"],
        end=row["end_date"],
        created_at=row["created_at"],
    )


def school_calendar_from_row(row: Mapping[str, Any]) -> SchoolCalendarPublic:
    return SchoolCalendarPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        school_id=str(row["school_id"]),
        calendar_id=str(row["calendar_id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def school_enrollment_from_row(row: Mapping[str, Any]) -> SchoolEnrollmentPublic:
    return SchoolEnrollmentPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]),
        calendar_id=str(row["calendar_id"]),
        created_at=row["created_at"],
    )


def school_employment_from_row(row: Mapping[str, Any]) -> SchoolEmploymentPublic:
    return SchoolEmploymentPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]),
        start_date=row["start_date"],
        end_date=row["end_date"],
        created_at=row["created_at"],
    )


def school_employment_assignment_from_row(
    row: Mapping[str, Any],
) -> SchoolEmploymentAssignmentPublic:
    return SchoolEmploymentAssignmentPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]),
        school_id=str(row["school_id"]),
        start_date=row["start_date"],
        end_date=row["end_date"],
        created_at=row["created_at"],
    )


def location_type_from_row(row: Mapping[str, Any]) -> LocationTypePublic:
    return LocationTypePublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def location_from_row(row: Mapping[str, Any]) -> LocationPublic:
    return LocationPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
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
            SELECT id, username, email, tenant_id, person_id, password_hash, created_at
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
        "tenant_id": user.tenant_id,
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
                WHERE jti = %s AND tenant_id = %s AND expires_at > now()
            ) AS revoked
            """,
            (payload["jti"], payload.get("tenant_id")),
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
            SELECT id, username, email, tenant_id, person_id, created_at
            FROM users
            WHERE id = %s
            """,
            (payload["sub"],),
        )

        if user:
            tenant_groups = fetch_one(
                session,
                """
                SELECT tenant_admin_group_id, tenant_users_group_id
                FROM tenants
                WHERE id = %s
                """,
                (user["tenant_id"],),
            )

            if not tenant_groups:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Tenant no longer exists.",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            has_basic_membership = fetch_one(
                session,
                """
                SELECT EXISTS(
                    SELECT 1
                    FROM user_group_memberships
                    WHERE tenant_id = %s
                      AND user_id = %s
                      AND user_group_id IN (%s, %s)
                ) AS has_membership
                """,
                (
                    user["tenant_id"],
                    user["id"],
                    tenant_groups["tenant_admin_group_id"],
                    tenant_groups["tenant_users_group_id"],
                ),
            )

            if not has_basic_membership or not has_basic_membership["has_membership"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="User is not a member of this tenant.",
                )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_from_row(user)


def get_current_tenant_admin(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
) -> UserPublic:
    with get_session() as session:
        tenant_groups = fetch_one(
            session,
            """
            SELECT tenant_admin_group_id
            FROM tenants
            WHERE id = %s
            """,
            (current_user.tenant_id,),
        )

        if not tenant_groups:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Tenant no longer exists.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        is_tenant_admin = fetch_one(
            session,
            """
            SELECT EXISTS(
                SELECT 1
                FROM user_group_memberships
                WHERE tenant_id = %s
                  AND user_id = %s
                  AND user_group_id = %s
            ) AS is_admin
            """,
            (current_user.tenant_id, current_user.id, tenant_groups["tenant_admin_group_id"]),
        )

    if not is_tenant_admin or not is_tenant_admin["is_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant admin access is required.",
        )

    return current_user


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
    tenant_name = f"{username} Tenant"

    with get_session() as session:
        created_user = None
        created_user_row = None
        created_tenant_row = None
        try:
            created_tenant_row = fetch_one(
                session,
                """
                INSERT INTO tenants (id, name)
                VALUES (%s, %s)
                RETURNING id, name, created_at
                """,
                (
                    generate_ulid(),
                    tenant_name,
                ),
            )

            tenant_admin_group_id, tenant_users_group_id = ensure_tenant_default_groups(
                session,
                str(created_tenant_row["id"]),
            )

            created_user_row = fetch_one(
                session,
                """
                INSERT INTO users (id, username, email, tenant_id, password_hash, person_id)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, username, email, tenant_id, person_id, created_at
                """,
                (
                    generate_ulid(),
                    username,
                    email,
                    created_tenant_row["id"],
                    password_hash.hash(user.password),
                    None,
                ),
            )

            ensure_user_membership(
                session,
                tenant_id=str(created_tenant_row["id"]),
                user_id=str(created_user_row["id"]),
                user_group_id=tenant_admin_group_id,
            )
            ensure_user_membership(
                session,
                tenant_id=str(created_tenant_row["id"]),
                user_id=str(created_user_row["id"]),
                user_group_id=tenant_users_group_id,
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A user with that username or email already exists.",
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
            INSERT INTO revoked_tokens (jti, user_id, tenant_id, expires_at)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (jti) DO NOTHING
            """,
            (payload["jti"], current_user.id, current_user.tenant_id, expires_at),
        )
        session.commit()

    clear_auth_cookie(response)
    return {"status": "signed out"}


@app.get("/auth/me", response_model=UserPublic)
def read_current_user(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    return current_user


@app.get("/auth/tenant-scope", response_model=TenantScopePublic)
def read_tenant_scope(current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_ids = resolve_accessible_tenant_ids(session, current_user)
        tenant_rows = fetch_all(
            session,
            """
            SELECT id, name
            FROM tenants
            WHERE id = ANY(%s)
            ORDER BY name ASC
            """,
            (tenant_ids,),
        )

    return {
        "tenants": [
            {
                "id": str(row["id"]),
                "name": row["name"],
            }
            for row in tenant_rows
        ],
        "can_select_all": len(tenant_ids) > 1,
    }


@app.get("/tenants", response_model=list[TenantPublic])
def list_tenants(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids(session, request, current_user)
        return [
            tenant_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, name, tenant_admin_group_id, tenant_users_group_id, created_at
                FROM tenants
                WHERE id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post("/tenants", response_model=TenantPublic, status_code=status.HTTP_201_CREATED)
def create_tenant(
    tenant: TenantCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    with get_session() as session:
        created_tenant_row = None
        try:
            created_tenant_row = fetch_one(
                session,
                """
                INSERT INTO tenants (id, name)
                VALUES (%s, %s)
                RETURNING id, name, created_at
                """,
                (
                    generate_ulid(),
                    tenant.name.strip(),
                ),
            )

            tenant_admin_group_id, tenant_users_group_id = ensure_tenant_default_groups(
                session,
                str(created_tenant_row["id"]),
            )

            execute_sql(
                session,
                """
                UPDATE users
                SET tenant_id = %s, updated_at = now()
                WHERE id = %s
                """,
                (created_tenant_row["id"], current_user.id),
            )

            ensure_user_membership(
                session,
                tenant_id=str(created_tenant_row["id"]),
                user_id=current_user.id,
                user_group_id=tenant_admin_group_id,
            )
            ensure_user_membership(
                session,
                tenant_id=str(created_tenant_row["id"]),
                user_id=current_user.id,
                user_group_id=tenant_users_group_id,
            )

            created_tenant_row = fetch_one(
                session,
                """
                SELECT id, name, tenant_admin_group_id, tenant_users_group_id, created_at
                FROM tenants
                WHERE id = %s
                """,
                (created_tenant_row["id"],),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A tenant with that name already exists.",
            )

        assert created_tenant_row is not None
        created_tenant = tenant_from_row(created_tenant_row)

    return created_tenant


@app.get("/asset-manufacturers", response_model=list[AssetManufacturerPublic])
def list_asset_manufacturers(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            asset_manufacturer_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, created_at
                FROM asset_manufacturers
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post(
    "/asset-manufacturers",
    response_model=AssetManufacturerPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_asset_manufacturer(
    asset_manufacturer: AssetManufacturerCreate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_id = resolve_tenant_write_id(session, request, current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        created_asset_manufacturer_row = None
        try:
            created_asset_manufacturer_row = fetch_one(
                session,
                """
                INSERT INTO asset_manufacturers (id, tenant_id, name)
                VALUES (%s, %s, %s)
                RETURNING id, tenant_id, name, created_at
                """,
                (generate_ulid(), tenant_id, asset_manufacturer.name.strip()),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset manufacturer with that name already exists.",
            )

        assert created_asset_manufacturer_row is not None
        created_asset_manufacturer = asset_manufacturer_from_row(created_asset_manufacturer_row)

    return created_asset_manufacturer


@app.put("/asset-manufacturers/{manufacturer_id}", response_model=AssetManufacturerPublic)
def update_asset_manufacturer(
    manufacturer_id: str,
    asset_manufacturer: AssetManufacturerCreate,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_id = resolve_tenant_write_id(session, request, current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        existing_asset_manufacturer_row = fetch_one(
            session,
            """
            SELECT id, tenant_id
            FROM asset_manufacturers
            WHERE id = %s
            """,
            (manufacturer_id,),
        )
        if not existing_asset_manufacturer_row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Asset manufacturer not found.",
            )
        if str(existing_asset_manufacturer_row["tenant_id"]) != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this asset manufacturer.",
            )

        updated_asset_manufacturer_row = None
        try:
            updated_asset_manufacturer_row = fetch_one(
                session,
                """
                UPDATE asset_manufacturers
                SET name = %s
                WHERE id = %s AND tenant_id = %s
                RETURNING id, tenant_id, name, created_at
                """,
                (asset_manufacturer.name.strip(), manufacturer_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset manufacturer with that name already exists.",
            )

        updated_asset_manufacturer = asset_manufacturer_from_row(updated_asset_manufacturer_row)

    return updated_asset_manufacturer


@app.delete("/asset-manufacturers/{manufacturer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset_manufacturer(
    manufacturer_id: str,
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_id = resolve_tenant_write_id(session, request, current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        row = fetch_one(
            session,
            """
            SELECT id, tenant_id
            FROM asset_manufacturers
            WHERE id = %s
            """,
            (manufacturer_id,),
        )
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Asset manufacturer not found.",
            )
        if str(row["tenant_id"]) != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this asset manufacturer.",
            )

        try:
            execute_sql(
                session,
                """
                DELETE FROM asset_manufacturers
                WHERE id = %s AND tenant_id = %s
                """,
                (manufacturer_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Asset manufacturer cannot be deleted while referenced by other records.",
            )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/asset-types", response_model=list[AssetTypePublic])
def list_asset_types(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            asset_type_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, end_of_support_label, created_at
                FROM asset_types
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post("/asset-types", response_model=AssetTypePublic, status_code=status.HTTP_201_CREATED)
def create_asset_type(
    asset_type: AssetTypeCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    with get_session() as session:
        created_asset_type_row = None
        try:
            created_asset_type_row = fetch_one(
                session,
                """
                INSERT INTO asset_types (id, tenant_id, name, end_of_support_label)
                VALUES (%s, %s, %s, %s)
                RETURNING id, tenant_id, name, end_of_support_label, created_at
                """,
                (
                    generate_ulid(),
                    current_user.tenant_id,
                    asset_type.name.strip(),
                    asset_type.end_of_support_label.strip() if asset_type.end_of_support_label else None,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset type with that name already exists.",
            )

        assert created_asset_type_row is not None
        created_asset_type = asset_type_from_row(created_asset_type_row)

    return created_asset_type


@app.get("/users", response_model=list[UserPublic])
def list_users(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids(session, request, current_user)
        return [user_from_row(row) for row in fetch_all(
            session,
            """
            SELECT id, username, email, tenant_id, person_id, created_at
            FROM users
            WHERE tenant_id = ANY(%s)
            ORDER BY created_at DESC
            """,
            (tenant_scope_ids,),
        )]


@app.get("/user-groups", response_model=list[UserGroupPublic])
def list_user_groups(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids(session, request, current_user)
        return [
            user_group_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, created_at
                FROM user_groups
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post("/user-groups", response_model=UserGroupPublic, status_code=status.HTTP_201_CREATED)
def create_user_group(
    user_group: UserGroupCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    with get_session() as session:
        created_user_group_row = None
        try:
            created_user_group_row = fetch_one(
                session,
                """
                INSERT INTO user_groups (id, tenant_id, name)
                VALUES (%s, %s, %s)
                RETURNING id, tenant_id, name, created_at
                """,
                (generate_ulid(), current_user.tenant_id, user_group.name.strip()),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A user group with that name already exists.",
            )

        assert created_user_group_row is not None
        created_user_group = user_group_from_row(created_user_group_row)

    return created_user_group


@app.get("/user-group-memberships", response_model=list[UserGroupMembershipPublic])
def list_user_group_memberships(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids(session, request, current_user)
        return [
            user_group_membership_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, user_id, user_group_id, created_at
                FROM user_group_memberships
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post(
    "/user-group-memberships",
    response_model=UserGroupMembershipPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_user_group_membership(
    user_group_membership: UserGroupMembershipCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="users",
            record_id=user_group_membership.user_id,
            tenant_id=current_user.tenant_id,
            missing_message="User does not exist.",
        )
        ensure_tenant_record_exists(
            session,
            table="user_groups",
            record_id=user_group_membership.user_group_id,
            tenant_id=current_user.tenant_id,
            missing_message="User group does not exist.",
        )

        created_user_group_membership_row = None
        try:
            created_user_group_membership_row = fetch_one(
                session,
                """
                INSERT INTO user_group_memberships (id, tenant_id, user_id, user_group_id)
                VALUES (%s, %s, %s, %s)
                RETURNING id, tenant_id, user_id, user_group_id, created_at
                """,
                (
                    generate_ulid(),
                    current_user.tenant_id,
                    user_group_membership.user_id,
                    user_group_membership.user_group_id,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="This user is already a member of that group.",
                foreign_key_message="User or user group does not exist.",
            )

        assert created_user_group_membership_row is not None
        created_user_group_membership = user_group_membership_from_row(
            created_user_group_membership_row,
        )

    return created_user_group_membership


@app.get("/asset-models", response_model=list[AssetModelPublic])
def list_asset_models(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            asset_model_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, tracking_type, asset_type_id, manufacturer_id, end_of_support, created_at
                FROM asset_models
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post("/asset-models", response_model=AssetModelPublic, status_code=status.HTTP_201_CREATED)
def create_asset_model(
    asset_model: AssetModelCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="asset_types",
            record_id=asset_model.asset_type_id,
            tenant_id=current_user.tenant_id,
            missing_message="Asset type does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="asset_manufacturers",
            record_id=asset_model.manufacturer_id,
            tenant_id=current_user.tenant_id,
            missing_message="Asset manufacturer does not exist.",
            include_root_shared=True,
        )

        created_asset_model = None
        created_asset_model_row = None
        try:
            created_asset_model_row = fetch_one(
                session,
                """
                INSERT INTO asset_models (
                    id,
                    tenant_id,
                    asset_type_id,
                    manufacturer_id,
                    name,
                    tracking_type,
                    end_of_support
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id, tenant_id, name, tracking_type, asset_type_id, manufacturer_id, end_of_support, created_at
                """,
                (
                    generate_ulid(),
                    current_user.tenant_id,
                    asset_model.asset_type_id,
                    asset_model.manufacturer_id,
                    asset_model.name.strip(),
                    asset_model.tracking_type,
                    asset_model.end_of_support,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset model with that name already exists.",
                foreign_key_message="Asset type or asset manufacturer does not exist.",
            )

        assert created_asset_model_row is not None
        created_asset_model = asset_model_from_row(created_asset_model_row)

    return created_asset_model


@app.get("/assets", response_model=list[AssetPublic])
def list_assets(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            asset_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, model_id, name, serial_number, quantity, created_at
                FROM assets
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post("/assets", response_model=AssetPublic, status_code=status.HTTP_201_CREATED)
def create_asset(
    asset: AssetCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    with get_session() as session:
        asset_model = fetch_one(
            session,
            """
            SELECT tracking_type
            FROM asset_models
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (asset.model_id, [current_user.tenant_id, ROOT_TENANT_ID]),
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
                INSERT INTO assets (id, tenant_id, model_id, name, serial_number, quantity)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, tenant_id, model_id, name, serial_number, quantity, created_at
                """,
                (
                    generate_ulid(),
                    current_user.tenant_id,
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
def list_asset_assignments(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            asset_assignment_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, asset_id, person_id, location_id, start_date, end_date, created_at
                FROM asset_assignments
                WHERE tenant_id = ANY(%s)
                ORDER BY start_date DESC, created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post(
    "/asset-assignments",
    response_model=AssetAssignmentPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_asset_assignment(
    assignment: AssetAssignmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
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
        ensure_tenant_record_exists(
            session,
            table="assets",
            record_id=assignment.asset_id,
            tenant_id=current_user.tenant_id,
            missing_message="Asset does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=assignment.person_id,
            tenant_id=current_user.tenant_id,
            missing_message="Person does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="locations",
            record_id=assignment.location_id,
            tenant_id=current_user.tenant_id,
            missing_message="Location does not exist.",
            include_root_shared=True,
        )

        created_assignment_row = None
        try:
            created_assignment_row = fetch_one(
                session,
                """
                INSERT INTO asset_assignments (
                    id, tenant_id, asset_id, person_id, location_id, start_date, end_date
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id, tenant_id, asset_id, person_id, location_id, start_date, end_date, created_at
                """,
                (
                    generate_ulid(),
                    current_user.tenant_id,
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
def list_asset_circulations(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            asset_circulation_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT
                    id,
                    tenant_id,
                    asset_id,
                    circulation_type,
                    person_id,
                    location_id,
                    occurred_at,
                    notes,
                    created_at
                FROM asset_circulations
                WHERE tenant_id = ANY(%s)
                ORDER BY occurred_at DESC, created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post(
    "/asset-circulations",
    response_model=AssetCirculationPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_asset_circulation(
    circulation: AssetCirculationCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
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
        ensure_tenant_record_exists(
            session,
            table="assets",
            record_id=circulation.asset_id,
            tenant_id=current_user.tenant_id,
            missing_message="Asset does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=circulation.person_id,
            tenant_id=current_user.tenant_id,
            missing_message="Person does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="locations",
            record_id=circulation.location_id,
            tenant_id=current_user.tenant_id,
            missing_message="Location does not exist.",
            include_root_shared=True,
        )

        created_circulation_row = None
        try:
            created_circulation_row = fetch_one(
                session,
                """
                INSERT INTO asset_circulations (
                    id,
                    tenant_id,
                    asset_id,
                    circulation_type,
                    person_id,
                    location_id,
                    occurred_at,
                    notes
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING
                    id,
                    tenant_id,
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
                    current_user.tenant_id,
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
def list_asset_repairs(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            asset_repair_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT
                    id,
                    tenant_id,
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
                WHERE tenant_id = ANY(%s)
                ORDER BY reported_at DESC, created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post("/asset-repairs", response_model=AssetRepairPublic, status_code=status.HTTP_201_CREATED)
def create_asset_repair(
    repair: AssetRepairCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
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
        ensure_tenant_record_exists(
            session,
            table="assets",
            record_id=repair.asset_id,
            tenant_id=current_user.tenant_id,
            missing_message="Asset does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="locations",
            record_id=repair.location_id,
            tenant_id=current_user.tenant_id,
            missing_message="Location does not exist.",
            include_root_shared=True,
        )

        created_repair_row = None
        try:
            created_repair_row = fetch_one(
                session,
                """
                INSERT INTO asset_repairs (
                    id,
                    tenant_id,
                    asset_id,
                    title,
                    description,
                    location_id,
                    status,
                    priority,
                    reported_at,
                    resolved_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING
                    id,
                    tenant_id,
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
                    current_user.tenant_id,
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
def list_persons(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            person_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, current_identity_id
                FROM persons
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post("/persons", response_model=PersonPublic, status_code=status.HTTP_201_CREATED)
def create_person(
    person: PersonCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="identities",
            record_id=person.current_identity_id,
            tenant_id=current_user.tenant_id,
            missing_message="Current identity does not exist.",
        )

        created_person_row = None
        try:
            created_person_row = fetch_one(
                session,
                """
                INSERT INTO persons (id, tenant_id, current_identity_id)
                VALUES (%s, %s, %s)
                RETURNING id, tenant_id, current_identity_id
                """,
                (generate_ulid(), current_user.tenant_id, person.current_identity_id),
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
def list_identities(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            identity_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, person_id, last_name, first_name, middle_name
                FROM identities
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post("/identities", response_model=IdentityPublic, status_code=status.HTTP_201_CREATED)
def create_identity(
    identity: IdentityCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    identity_id = generate_ulid()

    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=identity.person_id,
            tenant_id=current_user.tenant_id,
            missing_message="Person does not exist.",
        )

        created_identity_row = None
        try:
            created_identity_row = fetch_one(
                session,
                """
                INSERT INTO identities (id, tenant_id, person_id, last_name, first_name, middle_name)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, tenant_id, person_id, last_name, first_name, middle_name
                """,
                (
                    identity_id,
                    current_user.tenant_id,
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
                WHERE id = %s AND tenant_id = %s AND current_identity_id IS NULL
                """,
                (identity_id, identity.person_id, current_user.tenant_id),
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
def list_schools(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            school_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, created_at
                FROM schools
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post("/schools", response_model=SchoolPublic, status_code=status.HTTP_201_CREATED)
def create_school(
    request: Request,
    school: SchoolCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_id = resolve_tenant_write_id(session, request, current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        created_school_row = None
        try:
            created_school_row = fetch_one(
                session,
                """
                INSERT INTO schools (id, tenant_id, name)
                VALUES (%s, %s, %s)
                RETURNING id, tenant_id, name, created_at
                """,
                (generate_ulid(), tenant_id, school.name.strip()),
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
def list_school_years(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            school_year_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, start_date, end_date, created_at
                FROM school_years
                WHERE tenant_id = ANY(%s)
                ORDER BY start_date DESC, name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post("/school-years", response_model=SchoolYearPublic, status_code=status.HTTP_201_CREATED)
def create_school_year(
    request: Request,
    school_year: SchoolYearCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    if school_year.end < school_year.start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End date must be on or after start date.",
        )

    with get_session() as session:
        tenant_id = resolve_tenant_write_id(session, request, current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        created_school_year_row = None
        try:
            created_school_year_row = fetch_one(
                session,
                """
                INSERT INTO school_years (id, tenant_id, name, start_date, end_date)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, tenant_id, name, start_date, end_date, created_at
                """,
                (
                    generate_ulid(),
                    tenant_id,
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
def list_school_calendars(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            school_calendar_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, school_id, calendar_id, name, created_at
                FROM school_calendars
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post(
    "/school-calendars",
    response_model=SchoolCalendarPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_school_calendar(
    request: Request,
    school_calendar: SchoolCalendarCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_id = resolve_tenant_write_id(session, request, current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        ensure_tenant_record_exists(
            session,
            table="schools",
            record_id=school_calendar.school_id,
            tenant_id=tenant_id,
            missing_message="School does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="school_years",
            record_id=school_calendar.calendar_id,
            tenant_id=tenant_id,
            missing_message="School year does not exist.",
            include_root_shared=True,
        )

        created_school_calendar_row = None
        try:
            created_school_calendar_row = fetch_one(
                session,
                """
                INSERT INTO school_calendars (id, tenant_id, school_id, calendar_id, name)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, tenant_id, school_id, calendar_id, name, created_at
                """,
                (
                    generate_ulid(),
                    tenant_id,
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
def list_school_enrollments(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            school_enrollment_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, person_id, calendar_id, created_at
                FROM school_enrollments
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post(
    "/school-enrollments",
    response_model=SchoolEnrollmentPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_school_enrollment(
    request: Request,
    school_enrollment: SchoolEnrollmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_id = resolve_tenant_write_id(session, request, current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=school_enrollment.person_id,
            tenant_id=tenant_id,
            missing_message="Person does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="school_calendars",
            record_id=school_enrollment.calendar_id,
            tenant_id=tenant_id,
            missing_message="School calendar does not exist.",
            include_root_shared=True,
        )

        created_school_enrollment_row = None
        try:
            created_school_enrollment_row = fetch_one(
                session,
                """
                INSERT INTO school_enrollments (id, tenant_id, person_id, calendar_id)
                VALUES (%s, %s, %s, %s)
                RETURNING id, tenant_id, person_id, calendar_id, created_at
                """,
                (
                    generate_ulid(),
                    tenant_id,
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


@app.get("/school-employments", response_model=list[SchoolEmploymentPublic])
def list_school_employments(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            school_employment_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, person_id, start_date, end_date, created_at
                FROM school_employments
                WHERE tenant_id = ANY(%s)
                ORDER BY start_date DESC, created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post(
    "/school-employments",
    response_model=SchoolEmploymentPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_school_employment(
    request: Request,
    school_employment: SchoolEmploymentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    if school_employment.end_date and school_employment.end_date < school_employment.start_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End date must be on or after start date.",
        )

    with get_session() as session:
        tenant_id = resolve_tenant_write_id(session, request, current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=school_employment.person_id,
            tenant_id=tenant_id,
            missing_message="Person does not exist.",
            include_root_shared=True,
        )

        created_school_employment_row = None
        try:
            created_school_employment_row = fetch_one(
                session,
                """
                INSERT INTO school_employments (id, tenant_id, person_id, start_date, end_date)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, tenant_id, person_id, start_date, end_date, created_at
                """,
                (
                    generate_ulid(),
                    tenant_id,
                    school_employment.person_id,
                    school_employment.start_date,
                    school_employment.end_date,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Person does not exist.",
                check_message="End date must be on or after start date.",
            )

        assert created_school_employment_row is not None
        created_school_employment = school_employment_from_row(created_school_employment_row)

    return created_school_employment


@app.get(
    "/school-employment-assignments",
    response_model=list[SchoolEmploymentAssignmentPublic],
)
def list_school_employment_assignments(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            school_employment_assignment_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, person_id, school_id, start_date, end_date, created_at
                FROM school_employment_assignments
                WHERE tenant_id = ANY(%s)
                ORDER BY start_date DESC, created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post(
    "/school-employment-assignments",
    response_model=SchoolEmploymentAssignmentPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_school_employment_assignment(
    request: Request,
    school_employment_assignment: SchoolEmploymentAssignmentCreate,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    if (
        school_employment_assignment.end_date
        and school_employment_assignment.end_date < school_employment_assignment.start_date
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End date must be on or after start date.",
        )

    with get_session() as session:
        tenant_id = resolve_tenant_write_id(session, request, current_user)
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=school_employment_assignment.person_id,
            tenant_id=tenant_id,
            missing_message="Person does not exist.",
            include_root_shared=True,
        )
        person_employment = fetch_one(
            session,
            """
            SELECT id
            FROM school_employments
            WHERE tenant_id = ANY(%s) AND person_id = %s
            ORDER BY created_at DESC
            LIMIT 1
            """,
            ([tenant_id, ROOT_TENANT_ID], school_employment_assignment.person_id),
        )
        if not person_employment:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Person must have a school employment before assignment.",
            )
        ensure_tenant_record_exists(
            session,
            table="schools",
            record_id=school_employment_assignment.school_id,
            tenant_id=tenant_id,
            missing_message="School does not exist.",
            include_root_shared=True,
        )

        created_school_employment_assignment_row = None
        try:
            created_school_employment_assignment_row = fetch_one(
                session,
                """
                INSERT INTO school_employment_assignments (
                    id, tenant_id, person_id, school_id, start_date, end_date
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, tenant_id, person_id, school_id, start_date, end_date, created_at
                """,
                (
                    generate_ulid(),
                    tenant_id,
                    school_employment_assignment.person_id,
                    school_employment_assignment.school_id,
                    school_employment_assignment.start_date,
                    school_employment_assignment.end_date,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Person or school does not exist.",
                check_message="End date must be on or after start date.",
            )

        assert created_school_employment_assignment_row is not None
        created_school_employment_assignment = school_employment_assignment_from_row(
            created_school_employment_assignment_row,
        )

    return created_school_employment_assignment


@app.get("/location-types", response_model=list[LocationTypePublic])
def list_location_types(
    request: Request,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            location_type_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, created_at
                FROM location_types
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post(
    "/location-types",
    response_model=LocationTypePublic,
    status_code=status.HTTP_201_CREATED,
)
def create_location_type(
    location_type: LocationTypeCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    with get_session() as session:
        created_location_type_row = None
        try:
            created_location_type_row = fetch_one(
                session,
                """
                INSERT INTO location_types (id, tenant_id, name)
                VALUES (%s, %s, %s)
                RETURNING id, tenant_id, name, created_at
                """,
                (generate_ulid(), current_user.tenant_id, location_type.name.strip()),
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
def list_locations(request: Request, current_user: Annotated[UserPublic, Depends(get_current_user)]):
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids(session, request, current_user)
        return [
            location_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, parent_id, name, type_id, created_at
                FROM locations
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


@app.post("/locations", response_model=LocationPublic, status_code=status.HTTP_201_CREATED)
def create_location(
    location: LocationCreate,
    current_user: Annotated[UserPublic, Depends(get_current_tenant_admin)],
):
    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="locations",
            record_id=location.parent_id,
            tenant_id=current_user.tenant_id,
            missing_message="Parent location does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="location_types",
            record_id=location.type_id,
            tenant_id=current_user.tenant_id,
            missing_message="Location type does not exist.",
            include_root_shared=True,
        )

        created_location_row = None
        try:
            created_location_row = fetch_one(
                session,
                """
                INSERT INTO locations (id, tenant_id, parent_id, name, type_id)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, tenant_id, parent_id, name, type_id, created_at
                """,
                (
                    generate_ulid(),
                    current_user.tenant_id,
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
