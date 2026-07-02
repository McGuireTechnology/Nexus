from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

from backend.app.application.auth.tokens import decode_token, oauth2_scheme, resolve_token
from backend.app.domain.users import CurrentUser
from backend.app.infrastructure.database import fetch_one, get_session
from backend.app.infrastructure.mappers import current_user_from_row


def get_current_user(
    request: Request,
    bearer_token: Annotated[str | None, Depends(oauth2_scheme)],
) -> CurrentUser:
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
            SELECT
                u.id,
                u.username,
                u.email,
                COALESCE(s.current_tenant_id, p.default_tenant_id) AS current_tenant_id,
                COALESCE(s.current_project_id, p.default_project_id) AS current_project_id,
                COALESCE(s.current_school_id, p.default_school_id) AS current_school_id,
                COALESCE(s.current_school_year_id, p.default_school_year_id) AS current_school_year_id,
                COALESCE(s.current_school_calendar_id, p.default_school_calendar_id) AS current_school_calendar_id,
                u.person_id,
                u.deactivated_at,
                u.created_at
            FROM users u
            LEFT JOIN user_preferences p
              ON p.user_id = u.id
            LEFT JOIN user_sessions s
              ON s.user_id = u.id
             AND s.token_jti = %s
            WHERE u.id = %s
            """,
            (payload["jti"], payload["sub"]),
        )

        if user:
            if user["deactivated_at"]:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User is deactivated.",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            if not user["current_tenant_id"]:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Current tenant is not configured.",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            tenant_groups = fetch_one(
                session,
                """
                SELECT tenant_admin_group_id, tenant_users_group_id
                FROM tenants
                WHERE id = %s
                """,
                (user["current_tenant_id"],),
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
                    user["current_tenant_id"],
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

    return current_user_from_row(user)


def get_current_tenant_admin(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUser:
    with get_session() as session:
        tenant_groups = fetch_one(
            session,
            """
            SELECT tenant_admin_group_id
            FROM tenants
            WHERE id = %s
            """,
            (current_user.current_tenant_id,),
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
            (current_user.current_tenant_id, current_user.id, tenant_groups["tenant_admin_group_id"]),
        )

    if not is_tenant_admin or not is_tenant_admin["is_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant admin access is required.",
        )

    return current_user
