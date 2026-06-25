"""create asset manufacturers and extend asset models

Revision ID: 20260625_0016
Revises: 20260625_0015
Create Date: 2026-06-25 00:00:16.000000

"""
from typing import Sequence, Union

from alembic import op

from backend.app.ids import generate_ulid

revision: str = "20260625_0016"
down_revision: Union[str, None] = "20260625_0015"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

DEFAULT_MANUFACTURER_NAME = "Unspecified Manufacturer"


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS asset_manufacturers (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            name VARCHAR(120) NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CONSTRAINT asset_manufacturers_tenant_name_key UNIQUE (tenant_id, name)
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS asset_manufacturers_tenant_id_idx ON asset_manufacturers(tenant_id)"
    )

    op.execute("ALTER TABLE asset_models DROP CONSTRAINT IF EXISTS asset_models_name_key")
    op.execute(
        """
        ALTER TABLE asset_models
        ADD COLUMN IF NOT EXISTS manufacturer_id CHAR(26)
        """
    )
    op.execute(
        """
        ALTER TABLE asset_models
        ADD COLUMN IF NOT EXISTS end_of_support DATE
        """
    )

    bind = op.get_bind()
    tenant_rows = bind.exec_driver_sql("SELECT id FROM tenants ORDER BY created_at ASC").fetchall()
    for tenant_row in tenant_rows:
        tenant_id = str(tenant_row[0])
        manufacturer_id = generate_ulid()
        bind.exec_driver_sql(
            """
            INSERT INTO asset_manufacturers (id, tenant_id, name)
            VALUES (%s, %s, %s)
            ON CONFLICT (tenant_id, name) DO NOTHING
            """,
            (manufacturer_id, tenant_id, DEFAULT_MANUFACTURER_NAME),
        )
        bind.exec_driver_sql(
            """
            UPDATE asset_models
            SET manufacturer_id = %s
            WHERE tenant_id = %s AND manufacturer_id IS NULL
            """,
            (manufacturer_id, tenant_id),
        )

    op.execute("ALTER TABLE asset_models ALTER COLUMN manufacturer_id SET NOT NULL")
    op.execute(
        """
        ALTER TABLE asset_models
        ADD CONSTRAINT asset_models_manufacturer_id_fkey
        FOREIGN KEY (manufacturer_id)
        REFERENCES asset_manufacturers(id)
        ON DELETE RESTRICT
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS asset_models_manufacturer_id_idx ON asset_models(manufacturer_id)"
    )
    op.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS asset_models_tenant_name_key ON asset_models(tenant_id, name)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS asset_models_tenant_name_key")
    op.execute("DROP INDEX IF EXISTS asset_models_manufacturer_id_idx")
    op.execute("ALTER TABLE asset_models DROP CONSTRAINT IF EXISTS asset_models_manufacturer_id_fkey")
    op.execute("ALTER TABLE asset_models DROP COLUMN IF EXISTS end_of_support")
    op.execute("ALTER TABLE asset_models DROP COLUMN IF EXISTS manufacturer_id")
    op.execute("CREATE UNIQUE INDEX IF NOT EXISTS asset_models_name_key ON asset_models(name)")
    op.execute("DROP INDEX IF EXISTS asset_manufacturers_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS asset_manufacturers")
