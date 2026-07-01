"""add user and group lifecycle timestamps

Revision ID: 20260628_0030
Revises: 20260628_0029
Create Date: 2026-06-28 00:30:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0030"
down_revision: Union[str, None] = "20260628_0029"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS deactivated_at TIMESTAMPTZ")
    op.execute("ALTER TABLE user_groups ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ")
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS users_deactivated_at_idx
        ON users(deactivated_at)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS user_groups_archived_at_idx
        ON user_groups(archived_at)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS user_groups_archived_at_idx")
    op.execute("DROP INDEX IF EXISTS users_deactivated_at_idx")
    op.execute("ALTER TABLE user_groups DROP COLUMN IF EXISTS archived_at")
    op.execute("ALTER TABLE users DROP COLUMN IF EXISTS deactivated_at")
