"""add asset tracking types

Revision ID: 20260623_0007
Revises: 20260623_0006
Create Date: 2026-06-23 00:00:06.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260623_0007"
down_revision: Union[str, None] = "20260623_0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE asset_models
        ADD COLUMN IF NOT EXISTS tracking_type TEXT NOT NULL DEFAULT 'serialized'
        """
    )
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_constraint
                WHERE conname = 'asset_models_tracking_type_check'
            ) THEN
                ALTER TABLE asset_models
                ADD CONSTRAINT asset_models_tracking_type_check
                CHECK (tracking_type IN ('serialized', 'countable'));
            END IF;
        END
        $$;
        """
    )
    op.execute("ALTER TABLE assets ALTER COLUMN serial_number DROP NOT NULL")
    op.execute("ALTER TABLE assets ADD COLUMN IF NOT EXISTS quantity INTEGER NOT NULL DEFAULT 1")
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_constraint
                WHERE conname = 'assets_quantity_positive_check'
            ) THEN
                ALTER TABLE assets
                ADD CONSTRAINT assets_quantity_positive_check
                CHECK (quantity > 0);
            END IF;
        END
        $$;
        """
    )


def downgrade() -> None:
    op.execute("ALTER TABLE assets DROP CONSTRAINT IF EXISTS assets_quantity_positive_check")
    op.execute("ALTER TABLE assets DROP COLUMN IF EXISTS quantity")
    op.execute("ALTER TABLE asset_models DROP CONSTRAINT IF EXISTS asset_models_tracking_type_check")
    op.execute("ALTER TABLE asset_models DROP COLUMN IF EXISTS tracking_type")
