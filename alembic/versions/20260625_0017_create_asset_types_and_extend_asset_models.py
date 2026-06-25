"""create asset types and extend asset models

Revision ID: 20260625_0017
Revises: 20260625_0016
Create Date: 2026-06-25 00:00:17.000000

"""
from typing import Sequence, Union

from alembic import op

from backend.app.ids import generate_ulid

revision: str = "20260625_0017"
down_revision: Union[str, None] = "20260625_0016"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

DEFAULT_ASSET_TYPE_NAME = "Unspecified Type"


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS asset_types (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            name VARCHAR(120) NOT NULL,
            end_of_support_label VARCHAR(120),
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CONSTRAINT asset_types_tenant_name_key UNIQUE (tenant_id, name)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS asset_types_tenant_id_idx ON asset_types(tenant_id)")

    op.execute("ALTER TABLE asset_models DROP CONSTRAINT IF EXISTS asset_models_name_key")
    op.execute(
        """
        ALTER TABLE asset_models
        ADD COLUMN IF NOT EXISTS asset_type_id CHAR(26)
        """
    )

    bind = op.get_bind()
    tenant_rows = bind.exec_driver_sql("SELECT id FROM tenants ORDER BY created_at ASC").fetchall()
    for tenant_row in tenant_rows:
        tenant_id = str(tenant_row[0])
        asset_type_id = generate_ulid()
        bind.exec_driver_sql(
            """
            INSERT INTO asset_types (id, tenant_id, name, end_of_support_label)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (tenant_id, name) DO NOTHING
            """,
            (asset_type_id, tenant_id, DEFAULT_ASSET_TYPE_NAME, None),
        )
        bind.exec_driver_sql(
            """
            UPDATE asset_models
            SET asset_type_id = %s
            WHERE tenant_id = %s AND asset_type_id IS NULL
            """,
            (asset_type_id, tenant_id),
        )

    op.execute("ALTER TABLE asset_models ALTER COLUMN asset_type_id SET NOT NULL")
    op.execute(
        """
        ALTER TABLE asset_models
        ADD CONSTRAINT asset_models_asset_type_id_fkey
        FOREIGN KEY (asset_type_id)
        REFERENCES asset_types(id)
        ON DELETE RESTRICT
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS asset_models_asset_type_id_idx ON asset_models(asset_type_id)")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS asset_models_asset_type_id_idx")
    op.execute("ALTER TABLE asset_models DROP CONSTRAINT IF EXISTS asset_models_asset_type_id_fkey")
    op.execute("ALTER TABLE asset_models DROP COLUMN IF EXISTS asset_type_id")
    op.execute("CREATE UNIQUE INDEX IF NOT EXISTS asset_models_tenant_name_key ON asset_models(tenant_id, name)")
    op.execute("DROP INDEX IF EXISTS asset_types_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS asset_types")
