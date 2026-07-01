"""remove workspaces and expand projects

Revision ID: 20260628_0038
Revises: 20260628_0037
Create Date: 2026-06-28 00:38:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0038"
down_revision: Union[str, None] = "20260628_0037"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE projects ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ")
    op.execute("CREATE INDEX IF NOT EXISTS projects_archived_at_idx ON projects(archived_at)")
    op.execute("DROP INDEX IF EXISTS workspaces_tenant_default_key")
    op.execute("DROP INDEX IF EXISTS workspaces_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS workspaces")


def downgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS workspaces (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            name TEXT NOT NULL,
            description TEXT,
            is_default BOOLEAN NOT NULL DEFAULT FALSE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (char_length(name) > 0),
            CONSTRAINT workspaces_tenant_name_key UNIQUE (tenant_id, name)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS workspaces_tenant_id_idx ON workspaces(tenant_id)")
    op.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS workspaces_tenant_default_key
        ON workspaces(tenant_id)
        WHERE is_default
        """
    )
    op.execute("DROP INDEX IF EXISTS projects_archived_at_idx")
    op.execute("ALTER TABLE projects DROP COLUMN IF EXISTS archived_at")
