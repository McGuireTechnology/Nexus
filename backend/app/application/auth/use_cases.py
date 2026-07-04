from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from sqlalchemy.exc import IntegrityError

from backend.app.application.auth.tokens import create_access_token, decode_token
from backend.app.application.projects import ensure_tenant_project
from backend.app.application.tenancy import (
    ensure_tenant_default_groups,
    ensure_user_membership,
    normalize_email,
    raise_integrity_http_error,
    resolve_accessible_tenant_ids,
)
from backend.app.domain.tenants import TenantScopePublic
from backend.app.domain.users import UserCreate, UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import user_from_row
from backend.app.keys import object_key


password_hash = PasswordHash((Argon2Hasher(),))


def create_user_session(
    *,
    user_id: str,
    token_jti: str,
    current_tenant_id: str,
    current_project_id: str | None = None,
    current_school_id: str | None = None,
    current_school_year_id: str | None = None,
    current_school_calendar_id: str | None = None,
    expires_at: datetime,
) -> None:
    with get_session() as session:
        execute_sql(
            session,
            """
            INSERT INTO user_sessions (
                id,
                user_id,
                token_jti,
                current_tenant_id,
                current_project_id,
                current_school_id,
                current_school_year_id,
                current_school_calendar_id,
                expires_at
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (token_jti) DO UPDATE
            SET current_tenant_id = EXCLUDED.current_tenant_id,
                current_project_id = EXCLUDED.current_project_id,
                current_school_id = EXCLUDED.current_school_id,
                current_school_year_id = EXCLUDED.current_school_year_id,
                current_school_calendar_id = EXCLUDED.current_school_calendar_id,
                expires_at = EXCLUDED.expires_at,
                updated_at = now()
            """,
            (
                generate_ulid(),
                user_id,
                token_jti,
                current_tenant_id,
                current_project_id,
                current_school_id,
                current_school_year_id,
                current_school_calendar_id,
                expires_at,
            ),
        )
        session.commit()


def get_user_by_identifier(identifier: str) -> Mapping[str, Any] | None:
    normalized_identifier = identifier.strip().lower()

    with get_session() as session:
        return fetch_one(
            session,
            """
            SELECT
                u.id,
                u.username,
                u.email,
                p.default_tenant_id AS current_tenant_id,
                p.default_project_id AS current_project_id,
                p.default_school_id AS current_school_id,
                p.default_school_year_id AS current_school_year_id,
                p.default_school_calendar_id AS current_school_calendar_id,
                u.person_id,
                u.password_hash,
                u.deactivated_at,
                u.created_at
            FROM users u
            LEFT JOIN user_preferences p
              ON p.user_id = u.id
            WHERE lower(u.username) = %s OR lower(u.email) = %s
            """,
            (normalized_identifier, normalized_identifier),
        )


def sign_up_user(user: UserCreate) -> tuple[str, UserPublic]:
    email = normalize_email(user.email)
    username = user.username.strip()
    tenant_name = f"{username} Tenant"

    with get_session() as session:
        created_user_row = None
        created_tenant_row = None
        try:
            created_tenant_row = fetch_one(
                session,
                """
                INSERT INTO tenants (id, name, key)
                VALUES (%s, %s, %s)
                RETURNING id, name, key, created_at
                """,
                (generate_ulid(), tenant_name, object_key(None, username)),
            )

            tenant_admin_group_id, tenant_users_group_id = ensure_tenant_default_groups(
                session,
                str(created_tenant_row["id"]),
            )
            tenant_project_row = ensure_tenant_project(session, str(created_tenant_row["id"]))

            created_user_row = fetch_one(
                session,
                """
                INSERT INTO users (id, username, email, password_hash, person_id)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, username, email, person_id, deactivated_at, created_at
                """,
                (
                    generate_ulid(),
                    username,
                    email,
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
            execute_sql(
                session,
                """
                INSERT INTO user_preferences (user_id, default_tenant_id, default_project_id)
                VALUES (%s, %s, %s)
                ON CONFLICT (user_id) DO UPDATE
                SET default_tenant_id = EXCLUDED.default_tenant_id,
                    default_project_id = EXCLUDED.default_project_id,
                    updated_at = now()
                """,
                (created_user_row["id"], created_tenant_row["id"], tenant_project_row["id"]),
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
    token_payload = decode_token(access_token)
    create_user_session(
        user_id=created_user.id,
        token_jti=token_payload["jti"],
        current_tenant_id=str(created_tenant_row["id"]),
        current_project_id=str(tenant_project_row["id"]),
        current_school_id=None,
        current_school_year_id=None,
        current_school_calendar_id=None,
        expires_at=datetime.fromtimestamp(token_payload["exp"], tz=timezone.utc),
    )
    return access_token, created_user


def sign_in_user(identifier: str, password: str) -> tuple[str, UserPublic]:
    user = get_user_by_identifier(identifier)

    if not user or not password_hash.verify(password, user["password_hash"]):
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username, email, or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if user["deactivated_at"]:
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is deactivated.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user["current_tenant_id"]:
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Default tenant is not configured.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    public_user = user_from_row(user)
    access_token = create_access_token(public_user)
    token_payload = decode_token(access_token)
    create_user_session(
        user_id=public_user.id,
        token_jti=token_payload["jti"],
        current_tenant_id=str(user["current_tenant_id"]),
        current_project_id=str(user["current_project_id"]) if user["current_project_id"] else None,
        current_school_id=str(user["current_school_id"]) if user["current_school_id"] else None,
        current_school_year_id=(
            str(user["current_school_year_id"]) if user["current_school_year_id"] else None
        ),
        current_school_calendar_id=(
            str(user["current_school_calendar_id"]) if user["current_school_calendar_id"] else None
        ),
        expires_at=datetime.fromtimestamp(token_payload["exp"], tz=timezone.utc),
    )
    return access_token, public_user


def sign_out_user(current_user: UserPublic, token: str) -> None:
    payload = decode_token(token)
    from datetime import datetime, timezone

    expires_at = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)

    with get_session() as session:
        execute_sql(
            session,
            """
            INSERT INTO revoked_tokens (jti, user_id, tenant_id, expires_at)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (jti) DO NOTHING
            """,
            (payload["jti"], current_user.id, current_user.current_tenant_id, expires_at),
        )
        execute_sql(
            session,
            """
            DELETE FROM user_sessions
            WHERE token_jti = %s
              AND user_id = %s
            """,
            (payload["jti"], current_user.id),
        )
        session.commit()


def get_tenant_scope(current_user: UserPublic) -> TenantScopePublic:
    with get_session() as session:
        tenant_ids = resolve_accessible_tenant_ids(session, current_user)
        tenant_rows = fetch_all(
            session,
            """
            SELECT id, name, key
            FROM tenants
            WHERE id = ANY(%s)
            ORDER BY name ASC
            """,
            (tenant_ids,),
        )

    return TenantScopePublic(
        tenants=[
            {
                "id": str(row["id"]),
                "name": row["name"],
                "key": row["key"],
            }
            for row in tenant_rows
        ],
        can_select_all=len(tenant_ids) > 1,
    )
