"""add asset lifecycle

Revision ID: 20260628_0035
Revises: 20260628_0034
Create Date: 2026-06-28 00:35:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0035"
down_revision: Union[str, None] = "20260628_0034"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE assets ADD COLUMN IF NOT EXISTS status TEXT NOT NULL DEFAULT 'active'")
    op.execute("ALTER TABLE assets ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ")
    op.execute("ALTER TABLE assets ADD COLUMN IF NOT EXISTS retired_at TIMESTAMPTZ")
    op.execute("ALTER TABLE assets ADD COLUMN IF NOT EXISTS disposed_at TIMESTAMPTZ")
    op.execute("ALTER TABLE assets ADD COLUMN IF NOT EXISTS lost_at TIMESTAMPTZ")
    op.execute("ALTER TABLE assets ADD COLUMN IF NOT EXISTS stolen_at TIMESTAMPTZ")
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_constraint
                WHERE conname = 'assets_status_check'
            ) THEN
                ALTER TABLE assets
                ADD CONSTRAINT assets_status_check
                CHECK (status IN ('active', 'archived', 'retired', 'disposed', 'lost', 'stolen'));
            END IF;
        END
        $$;
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS assets_status_idx ON assets(status)")
    op.execute("CREATE INDEX IF NOT EXISTS assets_archived_at_idx ON assets(archived_at)")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS assets_archived_at_idx")
    op.execute("DROP INDEX IF EXISTS assets_status_idx")
    op.execute("ALTER TABLE assets DROP CONSTRAINT IF EXISTS assets_status_check")
    op.execute("ALTER TABLE assets DROP COLUMN IF EXISTS stolen_at")
    op.execute("ALTER TABLE assets DROP COLUMN IF EXISTS lost_at")
    op.execute("ALTER TABLE assets DROP COLUMN IF EXISTS disposed_at")
    op.execute("ALTER TABLE assets DROP COLUMN IF EXISTS retired_at")
    op.execute("ALTER TABLE assets DROP COLUMN IF EXISTS archived_at")
    op.execute("ALTER TABLE assets DROP COLUMN IF EXISTS status")
