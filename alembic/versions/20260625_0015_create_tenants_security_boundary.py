"""create tenants security boundary

Revision ID: 20260625_0015
Revises: 20260624_0014
Create Date: 2026-06-25 00:00:15.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260625_0015"
down_revision: Union[str, None] = "20260624_0014"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

DEFAULT_TENANT_ID = "00000000000000000000000000"


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS tenants (
            id CHAR(26) PRIMARY KEY,
            name VARCHAR(120) NOT NULL UNIQUE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        INSERT INTO tenants (id, name)
        VALUES ('00000000000000000000000000', 'Default Tenant')
        ON CONFLICT (id) DO NOTHING
        """
    )

    tables = [
        "users",
        "revoked_tokens",
        "asset_models",
        "assets",
        "asset_assignments",
        "asset_circulations",
        "asset_repairs",
        "persons",
        "identities",
        "schools",
        "school_years",
        "school_calendars",
        "school_enrollments",
        "location_types",
        "locations",
    ]

    for table_name in tables:
        op.execute(f"ALTER TABLE {table_name} ADD COLUMN IF NOT EXISTS tenant_id CHAR(26)")

        if table_name == "revoked_tokens":
            op.execute(
                """
                UPDATE revoked_tokens rt
                SET tenant_id = u.tenant_id
                FROM users u
                WHERE rt.user_id = u.id AND rt.tenant_id IS NULL
                """
            )
            op.execute(
                f"UPDATE revoked_tokens SET tenant_id = '{DEFAULT_TENANT_ID}' WHERE tenant_id IS NULL"
            )
        else:
            op.execute(
                f"UPDATE {table_name} SET tenant_id = '{DEFAULT_TENANT_ID}' WHERE tenant_id IS NULL"
            )

        op.execute(f"ALTER TABLE {table_name} ALTER COLUMN tenant_id SET NOT NULL")
        op.execute(
            f"""
            DO $$
            BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM pg_constraint
                    WHERE conname = '{table_name}_tenant_id_fkey'
                ) THEN
                    ALTER TABLE {table_name}
                    ADD CONSTRAINT {table_name}_tenant_id_fkey
                    FOREIGN KEY (tenant_id)
                    REFERENCES tenants(id)
                    ON DELETE RESTRICT;
                END IF;
            END
            $$;
            """
        )
        op.execute(
            f"CREATE INDEX IF NOT EXISTS {table_name}_tenant_id_idx ON {table_name}(tenant_id)"
        )


def downgrade() -> None:
    tables = [
        "revoked_tokens",
        "locations",
        "location_types",
        "school_enrollments",
        "school_calendars",
        "school_years",
        "schools",
        "identities",
        "persons",
        "asset_repairs",
        "asset_circulations",
        "asset_assignments",
        "assets",
        "asset_models",
        "users",
    ]

    for table_name in tables:
        op.execute(f"DROP INDEX IF EXISTS {table_name}_tenant_id_idx")
        op.execute(f"ALTER TABLE {table_name} DROP CONSTRAINT IF EXISTS {table_name}_tenant_id_fkey")
        op.execute(f"ALTER TABLE {table_name} DROP COLUMN IF EXISTS tenant_id")

    op.execute("DROP TABLE IF EXISTS tenants")
