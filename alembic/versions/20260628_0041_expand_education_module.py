"""expand education module

Revision ID: 20260628_0041
Revises: 20260628_0040
Create Date: 2026-06-28 00:00:41.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0041"
down_revision: Union[str, None] = "20260628_0040"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE schools ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ")
    op.execute("CREATE INDEX IF NOT EXISTS schools_archived_at_idx ON schools(archived_at)")

    op.execute("ALTER TABLE school_years ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ")
    op.execute("ALTER TABLE school_years ADD COLUMN IF NOT EXISTS is_current BOOLEAN NOT NULL DEFAULT false")
    op.execute("CREATE INDEX IF NOT EXISTS school_years_archived_at_idx ON school_years(archived_at)")
    op.execute("CREATE INDEX IF NOT EXISTS school_years_is_current_idx ON school_years(is_current)")

    op.execute("ALTER TABLE school_enrollments ADD COLUMN IF NOT EXISTS status TEXT NOT NULL DEFAULT 'enrolled'")
    op.execute("ALTER TABLE school_enrollments ADD COLUMN IF NOT EXISTS withdrawn_at TIMESTAMPTZ")
    op.execute("ALTER TABLE school_enrollments ADD COLUMN IF NOT EXISTS graduated_at TIMESTAMPTZ")
    op.execute("ALTER TABLE school_enrollments ADD COLUMN IF NOT EXISTS transferred_at TIMESTAMPTZ")
    op.execute("CREATE INDEX IF NOT EXISTS school_enrollments_status_idx ON school_enrollments(status)")

    op.execute("ALTER TABLE school_employments ADD COLUMN IF NOT EXISTS status TEXT NOT NULL DEFAULT 'active'")
    op.execute("CREATE INDEX IF NOT EXISTS school_employments_status_idx ON school_employments(status)")

    op.execute("ALTER TABLE school_employment_assignments ADD COLUMN IF NOT EXISTS status TEXT NOT NULL DEFAULT 'active'")
    op.execute("CREATE INDEX IF NOT EXISTS school_employment_assignments_status_idx ON school_employment_assignments(status)")

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS school_grade_levels (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            name VARCHAR(120) NOT NULL,
            sort_order INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (tenant_id, name)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS school_grade_levels_tenant_id_idx ON school_grade_levels(tenant_id)")

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS employment_assignment_types (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            name VARCHAR(120) NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (tenant_id, name)
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS employment_assignment_types_tenant_id_idx ON employment_assignment_types(tenant_id)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS employment_assignment_types_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS employment_assignment_types")
    op.execute("DROP INDEX IF EXISTS school_grade_levels_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS school_grade_levels")

    op.execute("DROP INDEX IF EXISTS school_employment_assignments_status_idx")
    op.execute("ALTER TABLE school_employment_assignments DROP COLUMN IF EXISTS status")
    op.execute("DROP INDEX IF EXISTS school_employments_status_idx")
    op.execute("ALTER TABLE school_employments DROP COLUMN IF EXISTS status")

    op.execute("DROP INDEX IF EXISTS school_enrollments_status_idx")
    op.execute("ALTER TABLE school_enrollments DROP COLUMN IF EXISTS transferred_at")
    op.execute("ALTER TABLE school_enrollments DROP COLUMN IF EXISTS graduated_at")
    op.execute("ALTER TABLE school_enrollments DROP COLUMN IF EXISTS withdrawn_at")
    op.execute("ALTER TABLE school_enrollments DROP COLUMN IF EXISTS status")

    op.execute("DROP INDEX IF EXISTS school_years_is_current_idx")
    op.execute("DROP INDEX IF EXISTS school_years_archived_at_idx")
    op.execute("ALTER TABLE school_years DROP COLUMN IF EXISTS is_current")
    op.execute("ALTER TABLE school_years DROP COLUMN IF EXISTS archived_at")
    op.execute("DROP INDEX IF EXISTS schools_archived_at_idx")
    op.execute("ALTER TABLE schools DROP COLUMN IF EXISTS archived_at")
