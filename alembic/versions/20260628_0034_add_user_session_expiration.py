"""add user session expiration

Revision ID: 20260628_0034
Revises: 20260628_0033
Create Date: 2026-06-28 00:34:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0034"
down_revision: Union[str, None] = "20260628_0033"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE user_sessions ADD COLUMN IF NOT EXISTS expires_at TIMESTAMPTZ")
    op.execute("UPDATE user_sessions SET expires_at = now() WHERE expires_at IS NULL")
    op.execute("ALTER TABLE user_sessions ALTER COLUMN expires_at SET NOT NULL")
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS user_sessions_expires_at_idx
        ON user_sessions(expires_at)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS user_sessions_expires_at_idx")
    op.execute("ALTER TABLE user_sessions DROP COLUMN IF EXISTS expires_at")
