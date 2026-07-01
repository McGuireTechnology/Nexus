"""create configuration items

Revision ID: 20260628_0036
Revises: 20260628_0035
Create Date: 2026-06-28 00:36:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0036"
down_revision: Union[str, None] = "20260628_0035"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS configuration_items (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            name VARCHAR(160) NOT NULL,
            ci_type VARCHAR(80),
            description TEXT,
            archived_at TIMESTAMPTZ,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (tenant_id, name)
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS configuration_items_tenant_id_idx
        ON configuration_items(tenant_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS configuration_items_archived_at_idx
        ON configuration_items(archived_at)
        """
    )

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS configuration_item_relationships (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            source_ci_id CHAR(26) NOT NULL REFERENCES configuration_items(id) ON DELETE CASCADE,
            target_ci_id CHAR(26) NOT NULL REFERENCES configuration_items(id) ON DELETE CASCADE,
            relationship_type VARCHAR(80) NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (source_ci_id <> target_ci_id),
            UNIQUE (tenant_id, source_ci_id, target_ci_id, relationship_type)
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS configuration_item_relationships_tenant_id_idx
        ON configuration_item_relationships(tenant_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS configuration_item_relationships_source_ci_id_idx
        ON configuration_item_relationships(source_ci_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS configuration_item_relationships_target_ci_id_idx
        ON configuration_item_relationships(target_ci_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS configuration_item_relationships_target_ci_id_idx")
    op.execute("DROP INDEX IF EXISTS configuration_item_relationships_source_ci_id_idx")
    op.execute("DROP INDEX IF EXISTS configuration_item_relationships_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS configuration_item_relationships")
    op.execute("DROP INDEX IF EXISTS configuration_items_archived_at_idx")
    op.execute("DROP INDEX IF EXISTS configuration_items_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS configuration_items")
