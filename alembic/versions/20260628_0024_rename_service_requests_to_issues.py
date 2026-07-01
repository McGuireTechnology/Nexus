"""rename service requests to issues

Revision ID: 20260628_0024
Revises: 20260628_0023
Create Date: 2026-06-28 00:00:24.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0024"
down_revision: Union[str, None] = "20260628_0023"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE IF EXISTS service_requests RENAME TO issues")
    op.execute("ALTER TABLE IF EXISTS issues RENAME COLUMN request_type TO issue_type")
    op.execute("ALTER TABLE IF EXISTS asset_repairs RENAME COLUMN request_id TO issue_id")

    op.execute("ALTER INDEX IF EXISTS service_requests_tenant_id_idx RENAME TO issues_tenant_id_idx")
    op.execute("ALTER INDEX IF EXISTS service_requests_request_type_idx RENAME TO issues_issue_type_idx")
    op.execute("ALTER INDEX IF EXISTS service_requests_status_idx RENAME TO issues_status_idx")
    op.execute("ALTER INDEX IF EXISTS asset_repairs_request_id_key RENAME TO asset_repairs_issue_id_key")
    op.execute("ALTER INDEX IF EXISTS asset_repairs_request_id_idx RENAME TO asset_repairs_issue_id_idx")

    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1
                FROM pg_constraint
                WHERE conname = 'asset_repairs_request_id_fkey'
            ) THEN
                ALTER TABLE asset_repairs
                RENAME CONSTRAINT asset_repairs_request_id_fkey TO asset_repairs_issue_id_fkey;
            END IF;
        END
        $$;
        """
    )
    op.execute("ALTER TABLE issues DROP CONSTRAINT IF EXISTS service_requests_request_type_check")
    op.execute("ALTER TABLE issues DROP CONSTRAINT IF EXISTS issues_issue_type_check")
    op.execute(
        """
        UPDATE issues
        SET issue_type = 'post_incident_analysis'
        WHERE issue_type = 'post_incident_review'
        """
    )
    op.execute(
        """
        ALTER TABLE issues
        ADD CONSTRAINT issues_issue_type_check
        CHECK (
            issue_type IN (
                'known_problem',
                'service_request',
                'change',
                'post_incident_analysis',
                'incident',
                'repair'
            )
        )
        """
    )


def downgrade() -> None:
    op.execute("ALTER TABLE issues DROP CONSTRAINT IF EXISTS issues_issue_type_check")
    op.execute(
        """
        UPDATE issues
        SET issue_type = 'post_incident_review'
        WHERE issue_type = 'post_incident_analysis'
        """
    )
    op.execute(
        """
        ALTER TABLE issues
        ADD CONSTRAINT service_requests_request_type_check
        CHECK (
            issue_type IN (
                'known_problem',
                'service_request',
                'change',
                'post_incident_review',
                'incident',
                'repair'
            )
        )
        """
    )
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1
                FROM pg_constraint
                WHERE conname = 'asset_repairs_issue_id_fkey'
            ) THEN
                ALTER TABLE asset_repairs
                RENAME CONSTRAINT asset_repairs_issue_id_fkey TO asset_repairs_request_id_fkey;
            END IF;
        END
        $$;
        """
    )
    op.execute("ALTER INDEX IF EXISTS asset_repairs_issue_id_idx RENAME TO asset_repairs_request_id_idx")
    op.execute("ALTER INDEX IF EXISTS asset_repairs_issue_id_key RENAME TO asset_repairs_request_id_key")
    op.execute("ALTER INDEX IF EXISTS issues_status_idx RENAME TO service_requests_status_idx")
    op.execute("ALTER INDEX IF EXISTS issues_issue_type_idx RENAME TO service_requests_request_type_idx")
    op.execute("ALTER INDEX IF EXISTS issues_tenant_id_idx RENAME TO service_requests_tenant_id_idx")
    op.execute("ALTER TABLE IF EXISTS asset_repairs RENAME COLUMN issue_id TO request_id")
    op.execute("ALTER TABLE IF EXISTS issues RENAME COLUMN issue_type TO request_type")
    op.execute("ALTER TABLE IF EXISTS issues RENAME TO service_requests")
