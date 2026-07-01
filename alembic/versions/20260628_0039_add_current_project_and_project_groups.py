"""add current project and project groups

Revision ID: 20260628_0039
Revises: 20260628_0038
Create Date: 2026-06-28 00:39:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0039"
down_revision: Union[str, None] = "20260628_0038"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE user_groups ADD COLUMN IF NOT EXISTS project_id CHAR(26)")
    op.execute("ALTER TABLE user_groups DROP CONSTRAINT IF EXISTS user_groups_tenant_name_key")
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_constraint
                WHERE conname = 'user_groups_project_id_fkey'
            ) THEN
                ALTER TABLE user_groups
                ADD CONSTRAINT user_groups_project_id_fkey
                FOREIGN KEY (project_id)
                REFERENCES projects(id)
                ON DELETE SET NULL;
            END IF;
        END
        $$;
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS user_groups_project_id_idx ON user_groups(project_id)")
    op.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS user_groups_tenant_name_key
        ON user_groups(tenant_id, name)
        WHERE project_id IS NULL
        """
    )
    op.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS user_groups_tenant_project_name_key
        ON user_groups(tenant_id, project_id, name)
        WHERE project_id IS NOT NULL
        """
    )

    op.execute("ALTER TABLE user_preferences ADD COLUMN IF NOT EXISTS default_project_id CHAR(26)")
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_constraint
                WHERE conname = 'user_preferences_default_project_id_fkey'
            ) THEN
                ALTER TABLE user_preferences
                ADD CONSTRAINT user_preferences_default_project_id_fkey
                FOREIGN KEY (default_project_id)
                REFERENCES projects(id)
                ON DELETE SET NULL;
            END IF;
        END
        $$;
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS user_preferences_default_project_id_idx
        ON user_preferences(default_project_id)
        """
    )

    op.execute("ALTER TABLE user_sessions ADD COLUMN IF NOT EXISTS current_project_id CHAR(26)")
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_constraint
                WHERE conname = 'user_sessions_current_project_id_fkey'
            ) THEN
                ALTER TABLE user_sessions
                ADD CONSTRAINT user_sessions_current_project_id_fkey
                FOREIGN KEY (current_project_id)
                REFERENCES projects(id)
                ON DELETE SET NULL;
            END IF;
        END
        $$;
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS user_sessions_current_project_id_idx
        ON user_sessions(current_project_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS user_sessions_current_project_id_idx")
    op.execute("ALTER TABLE user_sessions DROP CONSTRAINT IF EXISTS user_sessions_current_project_id_fkey")
    op.execute("ALTER TABLE user_sessions DROP COLUMN IF EXISTS current_project_id")

    op.execute("DROP INDEX IF EXISTS user_preferences_default_project_id_idx")
    op.execute("ALTER TABLE user_preferences DROP CONSTRAINT IF EXISTS user_preferences_default_project_id_fkey")
    op.execute("ALTER TABLE user_preferences DROP COLUMN IF EXISTS default_project_id")

    op.execute("DROP INDEX IF EXISTS user_groups_project_id_idx")
    op.execute("DROP INDEX IF EXISTS user_groups_tenant_project_name_key")
    op.execute("DROP INDEX IF EXISTS user_groups_tenant_name_key")
    op.execute("ALTER TABLE user_groups DROP CONSTRAINT IF EXISTS user_groups_project_id_fkey")
    op.execute("ALTER TABLE user_groups DROP COLUMN IF EXISTS project_id")
    op.execute(
        """
        ALTER TABLE user_groups
        ADD CONSTRAINT user_groups_tenant_name_key UNIQUE (tenant_id, name)
        """
    )
