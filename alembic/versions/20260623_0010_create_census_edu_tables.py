"""create census edu tables

Revision ID: 20260623_0010
Revises: 20260623_0009
Create Date: 2026-06-23 00:00:09.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260623_0010"
down_revision: Union[str, None] = "20260623_0009"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS schools (
            id CHAR(26) PRIMARY KEY,
            name VARCHAR(120) NOT NULL UNIQUE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS school_years (
            id CHAR(26) PRIMARY KEY,
            name VARCHAR(120) NOT NULL UNIQUE,
            start_date DATE NOT NULL,
            end_date DATE NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (end_date >= start_date)
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS school_calendars (
            id CHAR(26) PRIMARY KEY,
            school_id CHAR(26) NOT NULL REFERENCES schools(id) ON DELETE CASCADE,
            calendar_id CHAR(26) NOT NULL REFERENCES school_years(id) ON DELETE RESTRICT,
            name VARCHAR(120) NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS school_enrollments (
            id CHAR(26) PRIMARY KEY,
            person_id CHAR(26) NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
            calendar_id CHAR(26) NOT NULL REFERENCES school_calendars(id) ON DELETE CASCADE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS school_calendars_school_id_idx
        ON school_calendars(school_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS school_calendars_calendar_id_idx
        ON school_calendars(calendar_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS school_enrollments_person_id_idx
        ON school_enrollments(person_id)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS school_enrollments_calendar_id_idx
        ON school_enrollments(calendar_id)
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS school_enrollments_calendar_id_idx")
    op.execute("DROP INDEX IF EXISTS school_enrollments_person_id_idx")
    op.execute("DROP INDEX IF EXISTS school_calendars_calendar_id_idx")
    op.execute("DROP INDEX IF EXISTS school_calendars_school_id_idx")
    op.execute("DROP TABLE IF EXISTS school_enrollments")
    op.execute("DROP TABLE IF EXISTS school_calendars")
    op.execute("DROP TABLE IF EXISTS school_years")
    op.execute("DROP TABLE IF EXISTS schools")
