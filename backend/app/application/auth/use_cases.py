from collections.abc import Mapping
from typing import Any

from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from sqlalchemy.exc import IntegrityError

from backend.app.application.auth.tokens import create_access_token, decode_token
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


password_hash = PasswordHash((Argon2Hasher(),))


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
                INSERT INTO tenants (id, name)
                VALUES (%s, %s)
                RETURNING id, name, created_at
                """,
                (generate_ulid(), tenant_name),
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

    return create_access_token(created_user), created_user


def sign_in_user(identifier: str, password: str) -> tuple[str, UserPublic]:
    user = get_user_by_identifier(identifier)

    if not user or not password_hash.verify(password, user["password_hash"]):
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username, email, or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    public_user = user_from_row(user)
    return create_access_token(public_user), public_user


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
            (payload["jti"], current_user.id, current_user.tenant_id, expires_at),
        )
        session.commit()


def get_tenant_scope(current_user: UserPublic) -> TenantScopePublic:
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

    return TenantScopePublic(
        tenants=[
            {
                "id": str(row["id"]),
                "name": row["name"],
            }
            for row in tenant_rows
        ],
        can_select_all=len(tenant_ids) > 1,
    )