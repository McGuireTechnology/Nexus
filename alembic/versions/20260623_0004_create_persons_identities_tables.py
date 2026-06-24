"""create persons identities tables

Revision ID: 20260623_0004
Revises: 20260623_0003
Create Date: 2026-06-23 00:00:03.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260623_0004"
down_revision: Union[str, None] = "20260623_0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS persons (
            id CHAR(26) PRIMARY KEY,
            current_identity_id CHAR(26),
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS identities (
            id CHAR(26) PRIMARY KEY,
            person_id CHAR(26) NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
            last_name TEXT NOT NULL,
            first_name TEXT NOT NULL,
            middle_name TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        ALTER TABLE persons
        ADD CONSTRAINT persons_current_identity_id_fkey
        FOREIGN KEY (current_identity_id)
        REFERENCES identities(id)
        ON DELETE SET NULL
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS identities_person_id_idx
        ON identities(person_id)
        """
    )


def downgrade() -> None:
    op.execute("ALTER TABLE persons DROP CONSTRAINT IF EXISTS persons_current_identity_id_fkey")
    op.execute("DROP TABLE IF EXISTS identities")
    op.execute("DROP TABLE IF EXISTS persons")
