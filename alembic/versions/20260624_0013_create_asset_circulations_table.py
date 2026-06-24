"""create asset circulations table

Revision ID: 20260624_0013
Revises: 20260624_0012
Create Date: 2026-06-24 00:00:13.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260624_0013"
down_revision: Union[str, None] = "20260624_0012"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS asset_circulations (
            id CHAR(26) PRIMARY KEY,
            asset_id CHAR(26) NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
            circulation_type TEXT NOT NULL,
            person_id CHAR(26) REFERENCES persons(id) ON DELETE RESTRICT,
            location_id CHAR(26) REFERENCES locations(id) ON DELETE RESTRICT,
            occurred_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            notes TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (
                circulation_type IN (
                    'issued_to_person',
                    'returned_from_person',
                    'moved_to_location',
                    'received_at_location',
                    'location_confirmation'
                )
            )
        )
        """
    )

    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_circulations_asset_id_idx
        ON asset_circulations(asset_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_circulations_person_id_idx
        ON asset_circulations(person_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_circulations_location_id_idx
        ON asset_circulations(location_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS asset_circulations_location_id_idx")
    op.execute("DROP INDEX IF EXISTS asset_circulations_person_id_idx")
    op.execute("DROP INDEX IF EXISTS asset_circulations_asset_id_idx")
    op.execute("DROP TABLE IF EXISTS asset_circulations")
