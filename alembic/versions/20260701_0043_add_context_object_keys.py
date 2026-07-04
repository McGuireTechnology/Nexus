"""add context object keys

Revision ID: 20260701_0043
Revises: 20260701_0042
Create Date: 2026-07-01 00:43:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260701_0043"
down_revision: Union[str, None] = "20260701_0042"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _add_key(table: str, scope_column: str | None = None) -> None:
    op.execute(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS key VARCHAR(32)")
    scope_expression = scope_column or "'global'"
    op.execute(
        f"""
        WITH keyed AS (
            SELECT
                id,
                {scope_expression} AS scope_id,
                left(coalesce(nullif(regexp_replace(name, '[^A-Za-z0-9-]+', '', 'g'), ''), id), 32) AS base_key
            FROM {table}
            WHERE key IS NULL OR key = ''
        ),
        ranked AS (
            SELECT
                id,
                base_key,
                count(*) OVER (PARTITION BY scope_id, base_key) AS duplicate_count
            FROM keyed
        )
        UPDATE {table} target
        SET key = CASE
            WHEN ranked.duplicate_count > 1 THEN left(ranked.base_key, 27) || '-' || right(target.id, 4)
            ELSE ranked.base_key
        END
        FROM ranked
        WHERE target.id = ranked.id
        """
    )
    op.execute(f"UPDATE {table} SET key = left(id, 26) WHERE key IS NULL OR key = ''")
    op.execute(f"ALTER TABLE {table} ALTER COLUMN key SET NOT NULL")


def upgrade() -> None:
    _add_key("tenants")
    for table in ("projects", "schools", "school_years", "school_calendars"):
        _add_key(table, "tenant_id")

    op.execute("UPDATE projects SET key = 'TECH' WHERE name = 'Technology Service'")
    op.execute("UPDATE projects SET key = 'MAINT' WHERE name = 'Maintenance Service'")

    op.execute("CREATE UNIQUE INDEX IF NOT EXISTS tenants_key_key ON tenants(key)")
    op.execute("CREATE UNIQUE INDEX IF NOT EXISTS projects_tenant_key_key ON projects(tenant_id, key)")
    op.execute("CREATE UNIQUE INDEX IF NOT EXISTS schools_tenant_key_key ON schools(tenant_id, key)")
    op.execute("CREATE UNIQUE INDEX IF NOT EXISTS school_years_tenant_key_key ON school_years(tenant_id, key)")
    op.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS school_calendars_tenant_key_key ON school_calendars(tenant_id, key)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS school_calendars_tenant_key_key")
    op.execute("DROP INDEX IF EXISTS school_years_tenant_key_key")
    op.execute("DROP INDEX IF EXISTS schools_tenant_key_key")
    op.execute("DROP INDEX IF EXISTS projects_tenant_key_key")
    op.execute("DROP INDEX IF EXISTS tenants_key_key")

    for table in ("school_calendars", "school_years", "schools", "projects", "tenants"):
        op.execute(f"ALTER TABLE {table} DROP COLUMN IF EXISTS key")
