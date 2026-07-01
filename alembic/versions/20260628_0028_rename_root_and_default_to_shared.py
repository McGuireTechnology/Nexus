"""rename root and default to shared

Revision ID: 20260628_0028
Revises: 20260628_0027
Create Date: 2026-06-28 00:28:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0028"
down_revision: Union[str, None] = "20260628_0027"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        UPDATE tenants
        SET name = 'Shared Tenant',
            updated_at = now()
        WHERE id = '00000000000000000000000000'
        """
    )
    op.execute(
        """
        UPDATE workspaces
        SET name = 'Shared Workspace',
            updated_at = now()
        WHERE is_default = TRUE
          AND name = 'Default Workspace'
        """
    )


def downgrade() -> None:
    op.execute(
        """
        UPDATE tenants
        SET name = 'Root Tenant',
            updated_at = now()
        WHERE id = '00000000000000000000000000'
        """
    )
    op.execute(
        """
        UPDATE workspaces
        SET name = 'Default Workspace',
            updated_at = now()
        WHERE is_default = TRUE
          AND name = 'Shared Workspace'
        """
    )