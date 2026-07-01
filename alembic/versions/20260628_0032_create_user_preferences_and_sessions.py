"""create user preferences and sessions

Revision ID: 20260628_0032
Revises: 20260628_0031
Create Date: 2026-06-28 00:32:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0032"
down_revision: Union[str, None] = "20260628_0031"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS user_preferences (
            user_id CHAR(26) PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
            default_tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        INSERT INTO user_preferences (user_id, default_tenant_id)
        SELECT id, tenant_id
        FROM users
        ON CONFLICT (user_id) DO NOTHING
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS user_preferences_default_tenant_id_idx
        ON user_preferences(default_tenant_id)
        """
    )

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS user_sessions (
            id CHAR(26) PRIMARY KEY,
            user_id CHAR(26) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            token_jti CHAR(26) NOT NULL UNIQUE,
            current_tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS user_sessions_user_id_idx
        ON user_sessions(user_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS user_sessions_current_tenant_id_idx
        ON user_sessions(current_tenant_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS user_sessions_current_tenant_id_idx")
    op.execute("DROP INDEX IF EXISTS user_sessions_user_id_idx")
    op.execute("DROP TABLE IF EXISTS user_sessions")
    op.execute("DROP INDEX IF EXISTS user_preferences_default_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS user_preferences")
