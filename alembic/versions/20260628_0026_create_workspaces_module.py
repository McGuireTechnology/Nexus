"""create workspaces module

Revision ID: 20260628_0026
Revises: 20260628_0025
Create Date: 2026-06-28 00:00:26.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0026"
down_revision: Union[str, None] = "20260628_0025"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS workspaces (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            name TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (char_length(name) > 0),
            CONSTRAINT workspaces_tenant_name_key UNIQUE (tenant_id, name)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS workspaces_tenant_id_idx ON workspaces(tenant_id)")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS workspaces_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS workspaces")