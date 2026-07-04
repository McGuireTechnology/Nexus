"""add project reference to assets

Revision ID: 20260704_0046
Revises: 20260701_0045
Create Date: 2026-07-04 00:46:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260704_0046"
down_revision: Union[str, None] = "20260701_0045"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE assets ADD COLUMN IF NOT EXISTS project_id CHAR(26)")
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_constraint
                WHERE conname = 'assets_project_id_fkey'
            ) THEN
                ALTER TABLE assets
                ADD CONSTRAINT assets_project_id_fkey
                FOREIGN KEY (project_id)
                REFERENCES projects(id)
                ON DELETE SET NULL;
            END IF;
        END $$;
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS assets_project_id_idx ON assets(project_id)")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS assets_project_id_idx")
    op.execute("ALTER TABLE assets DROP CONSTRAINT IF EXISTS assets_project_id_fkey")
    op.execute("ALTER TABLE assets DROP COLUMN IF EXISTS project_id")
