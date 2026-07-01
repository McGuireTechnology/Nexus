"""add tenant lifecycle timestamp

Revision ID: 20260628_0031
Revises: 20260628_0030
Create Date: 2026-06-28 00:31:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0031"
down_revision: Union[str, None] = "20260628_0030"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE tenants ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ")
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS tenants_archived_at_idx
        ON tenants(archived_at)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS tenants_archived_at_idx")
    op.execute("ALTER TABLE tenants DROP COLUMN IF EXISTS archived_at")
