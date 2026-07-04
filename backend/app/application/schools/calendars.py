from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.domain.schools import SchoolCalendarCreate, SchoolCalendarPublic
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.keys import object_key
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import school_calendar_from_row


SCHOOL_CALENDAR_SELECT_COLUMNS = "id, tenant_id, school_id, calendar_id, name, key, created_at"


def list_school_calendars(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[SchoolCalendarPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            school_calendar_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {SCHOOL_CALENDAR_SELECT_COLUMNS}
                FROM school_calendars
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_school_calendar(
    school_calendar: SchoolCalendarCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolCalendarPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        ensure_tenant_record_exists(
            session,
            table="schools",
            record_id=school_calendar.school_id,
            tenant_id=tenant_id,
            missing_message="School does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="school_years",
            record_id=school_calendar.calendar_id,
            tenant_id=tenant_id,
            missing_message="School year does not exist.",
            include_root_shared=True,
        )

        created_school_calendar_row = None
        try:
            created_school_calendar_row = fetch_one(
                session,
                """
                INSERT INTO school_calendars (id, tenant_id, school_id, calendar_id, name, key)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING {SCHOOL_CALENDAR_SELECT_COLUMNS}
                """,
                (
                    generate_ulid(),
                    tenant_id,
                    school_calendar.school_id,
                    school_calendar.calendar_id,
                    school_calendar.name.strip(),
                    object_key(school_calendar.key, school_calendar.name),
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="School or school year does not exist.",
            )

        assert created_school_calendar_row is not None
        return school_calendar_from_row(created_school_calendar_row)


def list_school_calendars_for_school(
    school_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[SchoolCalendarPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            school_calendar_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {SCHOOL_CALENDAR_SELECT_COLUMNS}
                FROM school_calendars
                WHERE school_id = %s AND tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (school_id, tenant_scope_ids),
            )
        ]


def list_school_calendars_for_school_year(
    school_year_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[SchoolCalendarPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            school_calendar_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {SCHOOL_CALENDAR_SELECT_COLUMNS}
                FROM school_calendars
                WHERE calendar_id = %s AND tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (school_year_id, tenant_scope_ids),
            )
        ]
