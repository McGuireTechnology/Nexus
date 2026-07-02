"""add current education scope

Revision ID: 20260701_0042
Revises: 20260628_0041
Create Date: 2026-07-01 00:42:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260701_0042"
down_revision: Union[str, None] = "20260628_0041"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _add_fk(table: str, column: str, referenced_table: str, constraint_name: str) -> None:
    op.execute(
        f"""
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_constraint
                WHERE conname = '{constraint_name}'
            ) THEN
                ALTER TABLE {table}
                ADD CONSTRAINT {constraint_name}
                FOREIGN KEY ({column})
                REFERENCES {referenced_table}(id)
                ON DELETE SET NULL;
            END IF;
        END
        $$;
        """
    )


def upgrade() -> None:
    preference_columns = [
        ("default_school_id", "schools", "user_preferences_default_school_id_fkey"),
        ("default_school_year_id", "school_years", "user_preferences_default_school_year_id_fkey"),
        (
            "default_school_calendar_id",
            "school_calendars",
            "user_preferences_default_school_calendar_id_fkey",
        ),
    ]
    session_columns = [
        ("current_school_id", "schools", "user_sessions_current_school_id_fkey"),
        ("current_school_year_id", "school_years", "user_sessions_current_school_year_id_fkey"),
        ("current_school_calendar_id", "school_calendars", "user_sessions_current_school_calendar_id_fkey"),
    ]

    for column, referenced_table, constraint_name in preference_columns:
        op.execute(f"ALTER TABLE user_preferences ADD COLUMN IF NOT EXISTS {column} CHAR(26)")
        _add_fk("user_preferences", column, referenced_table, constraint_name)
        op.execute(f"CREATE INDEX IF NOT EXISTS user_preferences_{column}_idx ON user_preferences({column})")

    for column, referenced_table, constraint_name in session_columns:
        op.execute(f"ALTER TABLE user_sessions ADD COLUMN IF NOT EXISTS {column} CHAR(26)")
        _add_fk("user_sessions", column, referenced_table, constraint_name)
        op.execute(f"CREATE INDEX IF NOT EXISTS user_sessions_{column}_idx ON user_sessions({column})")


def downgrade() -> None:
    session_columns = [
        ("current_school_calendar_id", "user_sessions_current_school_calendar_id_fkey"),
        ("current_school_year_id", "user_sessions_current_school_year_id_fkey"),
        ("current_school_id", "user_sessions_current_school_id_fkey"),
    ]
    preference_columns = [
        ("default_school_calendar_id", "user_preferences_default_school_calendar_id_fkey"),
        ("default_school_year_id", "user_preferences_default_school_year_id_fkey"),
        ("default_school_id", "user_preferences_default_school_id_fkey"),
    ]

    for column, constraint_name in session_columns:
        op.execute(f"DROP INDEX IF EXISTS user_sessions_{column}_idx")
        op.execute(f"ALTER TABLE user_sessions DROP CONSTRAINT IF EXISTS {constraint_name}")
        op.execute(f"ALTER TABLE user_sessions DROP COLUMN IF EXISTS {column}")

    for column, constraint_name in preference_columns:
        op.execute(f"DROP INDEX IF EXISTS user_preferences_{column}_idx")
        op.execute(f"ALTER TABLE user_preferences DROP CONSTRAINT IF EXISTS {constraint_name}")
        op.execute(f"ALTER TABLE user_preferences DROP COLUMN IF EXISTS {column}")
