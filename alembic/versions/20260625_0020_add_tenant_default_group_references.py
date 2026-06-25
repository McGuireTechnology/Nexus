"""add tenant default group references

Revision ID: 20260625_0020
Revises: 20260625_0019
Create Date: 2026-06-25 00:00:20.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260625_0020"
down_revision: Union[str, None] = "20260625_0019"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TENANT_ADMINS_GROUP_NAME = "Tenant Admins"
TENANT_USERS_GROUP_NAME = "Tenant Users"


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE tenants
        ADD COLUMN IF NOT EXISTS tenant_admin_group_id CHAR(26),
        ADD COLUMN IF NOT EXISTS tenant_users_group_id CHAR(26)
        """
    )

    op.execute(
        """
        ALTER TABLE user_groups
        ADD CONSTRAINT user_groups_tenant_id_id_key UNIQUE (tenant_id, id)
        """
    )

    op.execute(
        f"""
        INSERT INTO user_groups (id, tenant_id, name)
        SELECT SUBSTRING(md5(t.id || '-tenant-admins') FOR 26), t.id, '{TENANT_ADMINS_GROUP_NAME}'
        FROM tenants t
        WHERE NOT EXISTS (
            SELECT 1
            FROM user_groups g
            WHERE g.tenant_id = t.id AND g.name = '{TENANT_ADMINS_GROUP_NAME}'
        )
        """
    )

    op.execute(
        f"""
        INSERT INTO user_groups (id, tenant_id, name)
        SELECT SUBSTRING(md5(t.id || '-tenant-users') FOR 26), t.id, '{TENANT_USERS_GROUP_NAME}'
        FROM tenants t
        WHERE NOT EXISTS (
            SELECT 1
            FROM user_groups g
            WHERE g.tenant_id = t.id AND g.name = '{TENANT_USERS_GROUP_NAME}'
        )
        """
    )

    op.execute(
        f"""
        UPDATE tenants t
        SET tenant_admin_group_id = g.id,
            updated_at = now()
        FROM user_groups g
        WHERE g.tenant_id = t.id
          AND g.name = '{TENANT_ADMINS_GROUP_NAME}'
          AND t.tenant_admin_group_id IS NULL
        """
    )

    op.execute(
        f"""
        UPDATE tenants t
        SET tenant_users_group_id = g.id,
            updated_at = now()
        FROM user_groups g
        WHERE g.tenant_id = t.id
          AND g.name = '{TENANT_USERS_GROUP_NAME}'
          AND t.tenant_users_group_id IS NULL
        """
    )

    op.execute(
        """
        INSERT INTO user_group_memberships (id, tenant_id, user_id, user_group_id)
        SELECT
            SUBSTRING(md5(u.id || '-tenant-users-membership') FOR 26),
            u.tenant_id,
            u.id,
            t.tenant_users_group_id
        FROM users u
        JOIN tenants t ON t.id = u.tenant_id
        LEFT JOIN user_group_memberships m
            ON m.tenant_id = u.tenant_id
            AND m.user_id = u.id
            AND m.user_group_id = t.tenant_users_group_id
        WHERE t.tenant_users_group_id IS NOT NULL
          AND m.id IS NULL
        """
    )

    op.execute(
        """
        INSERT INTO user_group_memberships (id, tenant_id, user_id, user_group_id)
        SELECT
            SUBSTRING(md5(u.id || '-tenant-admins-membership') FOR 26),
            u.tenant_id,
            u.id,
            t.tenant_admin_group_id
        FROM users u
        JOIN tenants t ON t.id = u.tenant_id
        JOIN (
            SELECT tenant_id, MIN(created_at) AS first_created
            FROM users
            GROUP BY tenant_id
        ) first_user
            ON first_user.tenant_id = u.tenant_id
            AND first_user.first_created = u.created_at
        LEFT JOIN user_group_memberships m
            ON m.tenant_id = u.tenant_id
            AND m.user_id = u.id
            AND m.user_group_id = t.tenant_admin_group_id
        WHERE t.tenant_admin_group_id IS NOT NULL
          AND m.id IS NULL
        """
    )

    op.execute("ALTER TABLE tenants ALTER COLUMN tenant_admin_group_id SET NOT NULL")
    op.execute("ALTER TABLE tenants ALTER COLUMN tenant_users_group_id SET NOT NULL")

    op.execute(
        """
        ALTER TABLE tenants
        ADD CONSTRAINT tenants_tenant_admin_group_id_tenant_fkey
        FOREIGN KEY (id, tenant_admin_group_id)
        REFERENCES user_groups (tenant_id, id)
        ON DELETE RESTRICT
        """
    )

    op.execute(
        """
        ALTER TABLE tenants
        ADD CONSTRAINT tenants_tenant_users_group_id_tenant_fkey
        FOREIGN KEY (id, tenant_users_group_id)
        REFERENCES user_groups (tenant_id, id)
        ON DELETE RESTRICT
        """
    )


def downgrade() -> None:
    op.execute("ALTER TABLE tenants DROP CONSTRAINT IF EXISTS tenants_tenant_users_group_id_tenant_fkey")
    op.execute("ALTER TABLE tenants DROP CONSTRAINT IF EXISTS tenants_tenant_admin_group_id_tenant_fkey")
    op.execute("ALTER TABLE tenants DROP COLUMN IF EXISTS tenant_users_group_id")
    op.execute("ALTER TABLE tenants DROP COLUMN IF EXISTS tenant_admin_group_id")
    op.execute("ALTER TABLE user_groups DROP CONSTRAINT IF EXISTS user_groups_tenant_id_id_key")
