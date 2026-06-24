"""create asset models

Revision ID: 20260623_0006
Revises: 20260623_0005
Create Date: 2026-06-23 00:00:05.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260623_0006"
down_revision: Union[str, None] = "20260623_0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS asset_models (
            id CHAR(26) PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("ALTER TABLE assets ADD COLUMN IF NOT EXISTS model_id CHAR(26)")
    op.execute(
        """
        INSERT INTO asset_models (id, name)
        SELECT '01KV0000000000000000000000', 'Unspecified'
        WHERE EXISTS (SELECT 1 FROM assets WHERE model_id IS NULL)
        ON CONFLICT (id) DO NOTHING
        """
    )
    op.execute(
        """
        UPDATE assets
        SET model_id = '01KV0000000000000000000000'
        WHERE model_id IS NULL
        """
    )
    op.execute(
        """
        ALTER TABLE assets
        ADD CONSTRAINT assets_model_id_fkey
        FOREIGN KEY (model_id)
        REFERENCES asset_models(id)
        ON DELETE RESTRICT
        """
    )
    op.execute("ALTER TABLE assets ALTER COLUMN model_id SET NOT NULL")
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS assets_model_id_idx
        ON assets(model_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS assets_model_id_idx")
    op.execute("ALTER TABLE assets DROP CONSTRAINT IF EXISTS assets_model_id_fkey")
    op.execute("ALTER TABLE assets DROP COLUMN IF EXISTS model_id")
    op.execute("DROP TABLE IF EXISTS asset_models")
