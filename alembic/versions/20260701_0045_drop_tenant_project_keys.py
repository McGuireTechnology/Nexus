"""drop tenant and project keys

Revision ID: 20260701_0045
Revises: 20260701_0044
Create Date: 2026-07-01 00:45:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260701_0045"
down_revision: Union[str, None] = "20260701_0044"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("DROP INDEX IF EXISTS projects_tenant_key_key")
    op.execute("DROP INDEX IF EXISTS tenants_key_key")
    op.execute("ALTER TABLE projects DROP COLUMN IF EXISTS key")
    op.execute("ALTER TABLE tenants DROP COLUMN IF EXISTS key")


def downgrade() -> None:
    pass
