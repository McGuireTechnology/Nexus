from fastapi import HTTPException, status
from sqlmodel import Session

from backend.app.core.config import ROOT_TENANT_ID, TENANT_ADMINS_GROUP_NAME, TENANT_USERS_GROUP_NAME
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one


def ensure_tenant_default_groups(session: Session, tenant_id: str) -> tuple[str, str]:
    tenant_admin_group = fetch_one(
        session,
        """
        SELECT id
        FROM user_groups
        WHERE tenant_id = %s AND name = %s AND project_id IS NULL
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
        WHERE tenant_id = %s AND name = %s AND project_id IS NULL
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

    if current_user.current_tenant_id not in tenant_ids:
        tenant_ids.append(current_user.current_tenant_id)

    return tenant_ids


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
