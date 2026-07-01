"""create projects module

Revision ID: 20260628_0025
Revises: 20260628_0024
Create Date: 2026-06-28 00:00:25.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0025"
down_revision: Union[str, None] = "20260628_0024"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ROOT_TENANT_ID = "00000000000000000000000000"
TECHNOLOGY_SERVICE_PROJECT_ID = "00000000000000000000000001"
MAINTENANCE_SERVICE_PROJECT_ID = "00000000000000000000000002"


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS projects (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            name TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (char_length(name) > 0),
            CONSTRAINT projects_tenant_name_key UNIQUE (tenant_id, name)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS projects_tenant_id_idx ON projects(tenant_id)")
    op.execute(
        f"""
        INSERT INTO projects (id, tenant_id, name, description)
        VALUES
            (
                '{TECHNOLOGY_SERVICE_PROJECT_ID}',
                '{ROOT_TENANT_ID}',
                'Technology Service',
                'Shared project for technology service work.'
            ),
            (
                '{MAINTENANCE_SERVICE_PROJECT_ID}',
                '{ROOT_TENANT_ID}',
                'Maintenance Service',
                'Shared project for maintenance service work.'
            )
        ON CONFLICT (id) DO UPDATE
        SET name = EXCLUDED.name,
            description = EXCLUDED.description
        """
    )

    op.execute("ALTER TABLE issues ADD COLUMN IF NOT EXISTS project_id CHAR(26)")
    op.execute(
        f"""
        UPDATE issues
        SET project_id = CASE
            WHEN issue_type = 'repair' THEN '{MAINTENANCE_SERVICE_PROJECT_ID}'
            ELSE '{TECHNOLOGY_SERVICE_PROJECT_ID}'
        END
        WHERE project_id IS NULL
        """
    )
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_constraint
                WHERE conname = 'issues_project_id_fkey'
            ) THEN
                ALTER TABLE issues
                ADD CONSTRAINT issues_project_id_fkey
                FOREIGN KEY (project_id)
                REFERENCES projects(id)
                ON DELETE SET NULL;
            END IF;
        END
        $$;
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS issues_project_id_idx ON issues(project_id)")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS issues_project_id_idx")
    op.execute("ALTER TABLE issues DROP CONSTRAINT IF EXISTS issues_project_id_fkey")
    op.execute("ALTER TABLE issues DROP COLUMN IF EXISTS project_id")
    op.execute("DROP INDEX IF EXISTS projects_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS projects")
