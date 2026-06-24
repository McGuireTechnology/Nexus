"""create locations tables

Revision ID: 20260623_0008
Revises: 20260623_0007
Create Date: 2026-06-23 00:00:07.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260623_0008"
down_revision: Union[str, None] = "20260623_0007"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS location_types (
            id CHAR(26) PRIMARY KEY,
            name VARCHAR(120) NOT NULL UNIQUE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS locations (
            id CHAR(26) PRIMARY KEY,
            parent_id CHAR(26) REFERENCES locations(id) ON DELETE SET NULL,
            name VARCHAR(120) NOT NULL,
            type_id CHAR(26) NOT NULL REFERENCES location_types(id) ON DELETE RESTRICT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS locations_parent_id_idx
        ON locations(parent_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS locations_type_id_idx
        ON locations(type_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS locations_type_id_idx")
    op.execute("DROP INDEX IF EXISTS locations_parent_id_idx")
    op.execute("DROP TABLE IF EXISTS locations")
    op.execute("DROP TABLE IF EXISTS location_types")
