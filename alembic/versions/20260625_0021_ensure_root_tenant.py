"""ensure shared tenant

Revision ID: 20260625_0021
Revises: 20260625_0020
Create Date: 2026-06-25 00:00:21.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260625_0021"
down_revision: Union[str, None] = "20260625_0020"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ROOT_TENANT_ID = "00000000000000000000000000"
ROOT_TENANT_NAME = "Shared Tenant"
DEFAULT_TENANT_NAME = "Default Tenant"


def upgrade() -> None:
    op.execute(
        f"""
        INSERT INTO tenants (id, name, tenant_admin_group_id, tenant_users_group_id)
        SELECT
            '{ROOT_TENANT_ID}',
            '{ROOT_TENANT_NAME}',
            admins.id,
            users_group.id
        FROM user_groups admins
        CROSS JOIN user_groups users_group
        WHERE admins.tenant_id = '{ROOT_TENANT_ID}'
          AND admins.name = 'Tenant Admins'
          AND users_group.tenant_id = '{ROOT_TENANT_ID}'
          AND users_group.name = 'Tenant Users'
        ON CONFLICT (id) DO UPDATE
        SET name = EXCLUDED.name,
            updated_at = now()
        """
    )


def downgrade() -> None:
    op.execute(
        f"""
        UPDATE tenants
        SET name = '{DEFAULT_TENANT_NAME}',
            updated_at = now()
        WHERE id = '{ROOT_TENANT_ID}'
        """
    )
