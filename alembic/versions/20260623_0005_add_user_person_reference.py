"""add user person reference

Revision ID: 20260623_0005
Revises: 20260623_0004
Create Date: 2026-06-23 00:00:04.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260623_0005"
down_revision: Union[str, None] = "20260623_0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS person_id CHAR(26)")
    op.execute(
        """
        ALTER TABLE users
        ADD CONSTRAINT users_person_id_fkey
        FOREIGN KEY (person_id)
        REFERENCES persons(id)
        ON DELETE SET NULL
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS users_person_id_idx
        ON users(person_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS users_person_id_idx")
    op.execute("ALTER TABLE users DROP CONSTRAINT IF EXISTS users_person_id_fkey")
    op.execute("ALTER TABLE users DROP COLUMN IF EXISTS person_id")
