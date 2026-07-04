"""global tenant and tenant projects

Revision ID: 20260701_0044
Revises: 20260701_0043
Create Date: 2026-07-01 00:44:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260701_0044"
down_revision: Union[str, None] = "20260701_0043"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ROOT_TENANT_ID = "00000000000000000000000000"
TENANT_PROJECT_NAME = "Tenant Project"
TENANT_PROJECT_KEY = "TENANT"
TENANT_PROJECT_DESCRIPTION = "Default project for tenant-level work."


def upgrade() -> None:
    op.execute(
        f"""
        UPDATE tenants
        SET name = 'Global Tenant',
            key = 'GLOBAL',
            updated_at = now()
        WHERE id = '{ROOT_TENANT_ID}'
        """
    )
    op.execute(
        f"""
        INSERT INTO projects (id, tenant_id, name, key, description)
        SELECT
            left(md5(t.id || '-tenant-project'), 26),
            t.id,
            '{TENANT_PROJECT_NAME}',
            '{TENANT_PROJECT_KEY}',
            '{TENANT_PROJECT_DESCRIPTION}'
        FROM tenants t
        ON CONFLICT (tenant_id, name) DO UPDATE
        SET key = EXCLUDED.key,
            description = COALESCE(projects.description, EXCLUDED.description),
            updated_at = now()
        """
    )
    op.execute(
        f"""
        UPDATE user_preferences preferences
        SET default_project_id = projects.id,
            updated_at = now()
        FROM projects
        WHERE preferences.default_project_id IS NULL
          AND preferences.default_tenant_id = projects.tenant_id
          AND projects.name = '{TENANT_PROJECT_NAME}'
        """
    )
    op.execute(
        f"""
        UPDATE user_sessions sessions
        SET current_project_id = projects.id,
            updated_at = now()
        FROM projects
        WHERE sessions.current_project_id IS NULL
          AND sessions.current_tenant_id = projects.tenant_id
          AND projects.name = '{TENANT_PROJECT_NAME}'
        """
    )


def downgrade() -> None:
    op.execute(
        f"""
        DELETE FROM projects
        WHERE name = '{TENANT_PROJECT_NAME}'
          AND key = '{TENANT_PROJECT_KEY}'
          AND description = '{TENANT_PROJECT_DESCRIPTION}'
        """
    )
    op.execute(
        f"""
        UPDATE tenants
        SET name = 'Shared Tenant',
            key = 'SharedTenant',
            updated_at = now()
        WHERE id = '{ROOT_TENANT_ID}'
        """
    )
