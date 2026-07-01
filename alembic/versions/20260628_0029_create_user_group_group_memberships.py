"""create user group group memberships

Revision ID: 20260628_0029
Revises: 20260628_0028
Create Date: 2026-06-28 00:29:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0029"
down_revision: Union[str, None] = "20260628_0028"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS user_group_group_memberships (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            parent_group_id CHAR(26) NOT NULL REFERENCES user_groups(id) ON DELETE CASCADE,
            member_group_id CHAR(26) NOT NULL REFERENCES user_groups(id) ON DELETE CASCADE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CONSTRAINT user_group_group_memberships_no_self_key
                CHECK (parent_group_id <> member_group_id),
            CONSTRAINT user_group_group_memberships_tenant_parent_member_key
                UNIQUE (tenant_id, parent_group_id, member_group_id)
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS user_group_group_memberships_tenant_id_idx
        ON user_group_group_memberships(tenant_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS user_group_group_memberships_parent_group_id_idx
        ON user_group_group_memberships(parent_group_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS user_group_group_memberships_member_group_id_idx
        ON user_group_group_memberships(member_group_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS user_group_group_memberships_member_group_id_idx")
    op.execute("DROP INDEX IF EXISTS user_group_group_memberships_parent_group_id_idx")
    op.execute("DROP INDEX IF EXISTS user_group_group_memberships_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS user_group_group_memberships")
