"""create user group memberships table

Revision ID: 20260625_0019
Revises: 20260625_0018
Create Date: 2026-06-25 00:00:19.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260625_0019"
down_revision: Union[str, None] = "20260625_0018"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS user_group_memberships (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            user_id CHAR(26) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            user_group_id CHAR(26) NOT NULL REFERENCES user_groups(id) ON DELETE CASCADE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CONSTRAINT user_group_memberships_tenant_user_group_user_key
                UNIQUE (tenant_id, user_group_id, user_id)
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS user_group_memberships_tenant_id_idx ON user_group_memberships(tenant_id)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS user_group_memberships_user_id_idx ON user_group_memberships(user_id)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS user_group_memberships_user_group_id_idx ON user_group_memberships(user_group_id)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS user_group_memberships_user_group_id_idx")
    op.execute("DROP INDEX IF EXISTS user_group_memberships_user_id_idx")
    op.execute("DROP INDEX IF EXISTS user_group_memberships_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS user_group_memberships")
