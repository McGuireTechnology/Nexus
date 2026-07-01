"""create service requests

Revision ID: 20260628_0023
Revises: 20260625_0022
Create Date: 2026-06-28 00:00:23.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0023"
down_revision: Union[str, None] = "20260625_0022"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS service_requests (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            request_type TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT NOT NULL DEFAULT 'open',
            priority TEXT NOT NULL DEFAULT 'normal',
            opened_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            closed_at TIMESTAMPTZ,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (char_length(title) > 0),
            CHECK (
                request_type IN (
                    'known_problem',
                    'service_request',
                    'change',
                    'post_incident_review',
                    'incident',
                    'repair'
                )
            ),
            CHECK (
                status IN (
                    'open',
                    'in_progress',
                    'resolved',
                    'cancelled'
                )
            ),
            CHECK (
                priority IN (
                    'low',
                    'normal',
                    'high',
                    'critical'
                )
            ),
            CHECK (closed_at IS NULL OR closed_at >= opened_at)
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS service_requests_tenant_id_idx
        ON service_requests(tenant_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS service_requests_request_type_idx
        ON service_requests(request_type)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS service_requests_status_idx
        ON service_requests(status)
        """
    )

    op.execute("ALTER TABLE asset_repairs ADD COLUMN IF NOT EXISTS request_id CHAR(26)")
    op.execute(
        """
        INSERT INTO service_requests (
            id,
            tenant_id,
            request_type,
            title,
            description,
            status,
            priority,
            opened_at,
            closed_at,
            created_at,
            updated_at
        )
        SELECT
            upper(substr(md5('repair:' || id), 1, 26)),
            tenant_id,
            'repair',
            title,
            description,
            status,
            priority,
            reported_at,
            resolved_at,
            created_at,
            updated_at
        FROM asset_repairs
        ON CONFLICT (id) DO NOTHING
        """
    )
    op.execute(
        """
        UPDATE asset_repairs
        SET request_id = upper(substr(md5('repair:' || id), 1, 26))
        WHERE request_id IS NULL
        """
    )
    op.execute("ALTER TABLE asset_repairs ALTER COLUMN request_id SET NOT NULL")
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_constraint
                WHERE conname = 'asset_repairs_request_id_fkey'
            ) THEN
                ALTER TABLE asset_repairs
                ADD CONSTRAINT asset_repairs_request_id_fkey
                FOREIGN KEY (request_id)
                REFERENCES service_requests(id)
                ON DELETE CASCADE;
            END IF;
        END
        $$;
        """
    )
    op.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS asset_repairs_request_id_key
        ON asset_repairs(request_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS asset_repairs_request_id_idx
        ON asset_repairs(request_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS asset_repairs_request_id_idx")
    op.execute("DROP INDEX IF EXISTS asset_repairs_request_id_key")
    op.execute("ALTER TABLE asset_repairs DROP CONSTRAINT IF EXISTS asset_repairs_request_id_fkey")
    op.execute("ALTER TABLE asset_repairs DROP COLUMN IF EXISTS request_id")
    op.execute("DROP INDEX IF EXISTS service_requests_status_idx")
    op.execute("DROP INDEX IF EXISTS service_requests_request_type_idx")
    op.execute("DROP INDEX IF EXISTS service_requests_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS service_requests")
