"""create asset repairs table

Revision ID: 20260624_0012
Revises: 20260624_0011
Create Date: 2026-06-24 00:00:12.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260624_0012"
down_revision: Union[str, None] = "20260624_0011"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS asset_repairs (
            id CHAR(26) PRIMARY KEY,
            asset_id CHAR(26) NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
            title TEXT NOT NULL,
            description TEXT,
            location_id CHAR(26) REFERENCES locations(id) ON DELETE RESTRICT,
            status TEXT NOT NULL DEFAULT 'open',
            priority TEXT NOT NULL DEFAULT 'normal',
            reported_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            resolved_at TIMESTAMPTZ,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (char_length(title) > 0),
            CHECK (
                status IN (
                    'open',
                    'in_progress',
                    'resolved',
                    'cancelled'
                )
            ),
            CHECK (
                priority IN (
                    'low',
                    'normal',
                    'high',
                    'critical'
                )
            ),
            CHECK (resolved_at IS NULL OR resolved_at >= reported_at)
        )
        """
    )

    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_repairs_asset_id_idx
        ON asset_repairs(asset_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_repairs_location_id_idx
        ON asset_repairs(location_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_repairs_status_idx
        ON asset_repairs(status)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS asset_repairs_status_idx")
    op.execute("DROP INDEX IF EXISTS asset_repairs_location_id_idx")
    op.execute("DROP INDEX IF EXISTS asset_repairs_asset_id_idx")
    op.execute("DROP TABLE IF EXISTS asset_repairs")
