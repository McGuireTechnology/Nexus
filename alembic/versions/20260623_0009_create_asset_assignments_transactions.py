"""create asset assignments transactions

Revision ID: 20260623_0009
Revises: 20260623_0008
Create Date: 2026-06-23 00:00:08.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260623_0009"
down_revision: Union[str, None] = "20260623_0008"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS asset_assignments (
            id CHAR(26) PRIMARY KEY,
            asset_id CHAR(26) NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
            person_id CHAR(26) REFERENCES persons(id) ON DELETE RESTRICT,
            location_id CHAR(26) REFERENCES locations(id) ON DELETE RESTRICT,
            start_date DATE NOT NULL,
            end_date DATE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK ((person_id IS NOT NULL)::int + (location_id IS NOT NULL)::int = 1),
            CHECK (end_date IS NULL OR end_date >= start_date)
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS asset_transactions (
            id CHAR(26) PRIMARY KEY,
            asset_id CHAR(26) NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
            transaction_type TEXT NOT NULL,
            person_id CHAR(26) REFERENCES persons(id) ON DELETE RESTRICT,
            location_id CHAR(26) REFERENCES locations(id) ON DELETE RESTRICT,
            occurred_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            notes TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (
                transaction_type IN (
                    'given_to_person',
                    'moved_to_location',
                    'received_into_location',
                    'maintenance',
                    'location_confirmation'
                )
            )
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_assignments_asset_id_idx
        ON asset_assignments(asset_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_assignments_person_id_idx
        ON asset_assignments(person_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_assignments_location_id_idx
        ON asset_assignments(location_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_transactions_asset_id_idx
        ON asset_transactions(asset_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_transactions_person_id_idx
        ON asset_transactions(person_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_transactions_location_id_idx
        ON asset_transactions(location_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS asset_transactions_location_id_idx")
    op.execute("DROP INDEX IF EXISTS asset_transactions_person_id_idx")
    op.execute("DROP INDEX IF EXISTS asset_transactions_asset_id_idx")
    op.execute("DROP INDEX IF EXISTS asset_assignments_location_id_idx")
    op.execute("DROP INDEX IF EXISTS asset_assignments_person_id_idx")
    op.execute("DROP INDEX IF EXISTS asset_assignments_asset_id_idx")
    op.execute("DROP TABLE IF EXISTS asset_transactions")
    op.execute("DROP TABLE IF EXISTS asset_assignments")
