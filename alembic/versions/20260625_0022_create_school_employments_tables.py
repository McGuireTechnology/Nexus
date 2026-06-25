"""create school employments tables

Revision ID: 20260625_0022
Revises: 20260625_0021
Create Date: 2026-06-25 00:00:22.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260625_0022"
down_revision: Union[str, None] = "20260625_0021"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS school_employments (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            person_id CHAR(26) NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
            start_date DATE NOT NULL,
            end_date DATE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (end_date IS NULL OR end_date >= start_date)
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS school_employment_assignments (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            person_id CHAR(26) NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
            school_id CHAR(26) NOT NULL REFERENCES schools(id) ON DELETE CASCADE,
            start_date DATE NOT NULL,
            end_date DATE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (end_date IS NULL OR end_date >= start_date)
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS school_employments_tenant_id_idx
        ON school_employments(tenant_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS school_employments_person_id_idx
        ON school_employments(person_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS school_employment_assignments_tenant_id_idx
        ON school_employment_assignments(tenant_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS school_employment_assignments_person_id_idx
        ON school_employment_assignments(person_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS school_employment_assignments_school_id_idx
        ON school_employment_assignments(school_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS school_employment_assignments_school_id_idx")
    op.execute("DROP INDEX IF EXISTS school_employment_assignments_person_id_idx")
    op.execute("DROP INDEX IF EXISTS school_employment_assignments_tenant_id_idx")
    op.execute("DROP INDEX IF EXISTS school_employments_person_id_idx")
    op.execute("DROP INDEX IF EXISTS school_employments_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS school_employment_assignments")
    op.execute("DROP TABLE IF EXISTS school_employments")
