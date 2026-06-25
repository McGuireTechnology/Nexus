"""create user groups table

Revision ID: 20260625_0018
Revises: 20260625_0017
Create Date: 2026-06-25 00:00:18.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260625_0018"
down_revision: Union[str, None] = "20260625_0017"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS user_groups (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            name VARCHAR(120) NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CONSTRAINT user_groups_tenant_name_key UNIQUE (tenant_id, name)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS user_groups_tenant_id_idx ON user_groups(tenant_id)")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS user_groups_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS user_groups")
