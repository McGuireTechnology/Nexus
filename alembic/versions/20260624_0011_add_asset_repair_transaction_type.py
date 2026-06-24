"""add asset repair transaction type

Revision ID: 20260624_0011
Revises: 20260623_0010
Create Date: 2026-06-24 00:00:11.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260624_0011"
down_revision: Union[str, None] = "20260623_0010"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE asset_transactions
        DROP CONSTRAINT IF EXISTS asset_transactions_transaction_type_check
        """
    )

    op.execute(
        """
        DO $$
        DECLARE
            current_constraint RECORD;
        BEGIN
            FOR current_constraint IN
                SELECT c.conname
                FROM pg_constraint c
                WHERE c.conrelid = 'asset_transactions'::regclass
                  AND c.contype = 'c'
                  AND pg_get_constraintdef(c.oid) ILIKE '%transaction_type IN (%'
            LOOP
                EXECUTE format(
                    'ALTER TABLE asset_transactions DROP CONSTRAINT %I',
                    current_constraint.conname
                );
            END LOOP;
        END
        $$;
        """
    )

    op.execute(
        """
        ALTER TABLE asset_transactions
        ADD CONSTRAINT asset_transactions_transaction_type_check
        CHECK (
            transaction_type IN (
                'given_to_person',
                'moved_to_location',
                'received_into_location',
                'maintenance',
                'repair',
                'location_confirmation'
            )
        )
        """
    )


def downgrade() -> None:
    op.execute(
        """
        ALTER TABLE asset_transactions
        DROP CONSTRAINT IF EXISTS asset_transactions_transaction_type_check
        """
    )

    op.execute(
        """
        ALTER TABLE asset_transactions
        ADD CONSTRAINT asset_transactions_transaction_type_check
        CHECK (
            transaction_type IN (
                'given_to_person',
                'moved_to_location',
                'received_into_location',
                'maintenance',
                'location_confirmation'
            )
        )
        """
    )
