"""create assets table

Revision ID: 20260623_0003
Revises: 20260623_0002
Create Date: 2026-06-23 00:00:02.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260623_0003"
down_revision: Union[str, None] = "20260623_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS assets (
            id CHAR(26) PRIMARY KEY,
            name TEXT NOT NULL,
            serial_number TEXT NOT NULL UNIQUE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS assets")
