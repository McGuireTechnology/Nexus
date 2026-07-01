"""drop tenant ownership from users

Revision ID: 20260628_0033
Revises: 20260628_0032
Create Date: 2026-06-28 00:33:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0033"
down_revision: Union[str, None] = "20260628_0032"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ROOT_TENANT_ID = "00000000000000000000000000"


def upgrade() -> None:
    op.execute("ALTER TABLE users DROP CONSTRAINT IF EXISTS users_tenant_id_fkey")
    op.execute("DROP INDEX IF EXISTS users_tenant_id_idx")
    op.execute("ALTER TABLE users DROP COLUMN IF EXISTS tenant_id")


def downgrade() -> None:
    op.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS tenant_id CHAR(26)")
    op.execute(
        f"""
        UPDATE users u
        SET tenant_id = COALESCE(p.default_tenant_id, '{ROOT_TENANT_ID}')
        FROM user_preferences p
        WHERE p.user_id = u.id
        """
    )
    op.execute(
        f"""
        UPDATE users
        SET tenant_id = '{ROOT_TENANT_ID}'
        WHERE tenant_id IS NULL
        """
    )
    op.execute("ALTER TABLE users ALTER COLUMN tenant_id SET NOT NULL")
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_constraint
                WHERE conname = 'users_tenant_id_fkey'
            ) THEN
                ALTER TABLE users
                ADD CONSTRAINT users_tenant_id_fkey
                FOREIGN KEY (tenant_id)
                REFERENCES tenants(id)
                ON DELETE RESTRICT;
            END IF;
        END
        $$;
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS users_tenant_id_idx ON users(tenant_id)")
