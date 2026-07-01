from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
)
from backend.app.application.schools.common import (
    education_not_found,
    read_education_record_for_write,
    resolve_education_write_tenant,
)
from backend.app.domain.schools import (
    SchoolEnrollmentCreate,
    SchoolEnrollmentPublic,
    SchoolEnrollmentUpdate,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import school_enrollment_from_row


SCHOOL_ENROLLMENT_SELECT_COLUMNS = """
id, tenant_id, person_id, calendar_id, status, withdrawn_at, graduated_at,
transferred_at, created_at
"""


def list_school_enrollments(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[SchoolEnrollmentPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            school_enrollment_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {SCHOOL_ENROLLMENT_SELECT_COLUMNS}
                FROM school_enrollments
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_school_enrollment(
    school_enrollment: SchoolEnrollmentCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEnrollmentPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=school_enrollment.person_id,
            tenant_id=tenant_id,
            missing_message="Person does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="school_calendars",
            record_id=school_enrollment.calendar_id,
            tenant_id=tenant_id,
            missing_message="School calendar does not exist.",
            include_root_shared=True,
        )

        created_school_enrollment_row = None
        try:
            created_school_enrollment_row = fetch_one(
                session,
                """
                INSERT INTO school_enrollments (id, tenant_id, person_id, calendar_id)
                VALUES (%s, %s, %s, %s)
                RETURNING id, tenant_id, person_id, calendar_id, status, withdrawn_at,
                    graduated_at, transferred_at, created_at
                """,
                (
                    generate_ulid(),
                    tenant_id,
                    school_enrollment.person_id,
                    school_enrollment.calendar_id,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Person or school calendar does not exist.",
            )

        assert created_school_enrollment_row is not None
        return school_enrollment_from_row(created_school_enrollment_row)


def read_school_enrollment(
    school_enrollment_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEnrollmentPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            f"""
            SELECT {SCHOOL_ENROLLMENT_SELECT_COLUMNS}
            FROM school_enrollments
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (school_enrollment_id, tenant_scope_ids),
        )
        if not row:
            raise education_not_found("School enrollment")
        return school_enrollment_from_row(row)


def _validate_enrollment_refs(session, *, person_id: str, calendar_id: str, tenant_id: str) -> None:
    ensure_tenant_record_exists(
        session,
        table="persons",
        record_id=person_id,
        tenant_id=tenant_id,
        missing_message="Person does not exist.",
        include_root_shared=True,
    )
    ensure_tenant_record_exists(
        session,
        table="school_calendars",
        record_id=calendar_id,
        tenant_id=tenant_id,
        missing_message="School calendar does not exist.",
        include_root_shared=True,
    )


def update_school_enrollment(
    school_enrollment_id: str,
    school_enrollment: SchoolEnrollmentUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEnrollmentPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = read_education_record_for_write(
            session,
            table="school_enrollments",
            record_id=school_enrollment_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_ENROLLMENT_SELECT_COLUMNS,
            resource="School enrollment",
        )
        person_id = school_enrollment.person_id or existing["person_id"]
        calendar_id = school_enrollment.calendar_id or existing["calendar_id"]
        _validate_enrollment_refs(session, person_id=person_id, calendar_id=calendar_id, tenant_id=tenant_id)
        try:
            row = fetch_one(
                session,
                f"""
                UPDATE school_enrollments
                SET person_id = %s, calendar_id = %s, updated_at = now()
                WHERE id = %s AND tenant_id = %s
                RETURNING {SCHOOL_ENROLLMENT_SELECT_COLUMNS}
                """,
                (person_id, calendar_id, school_enrollment_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(exc, foreign_key_message="Person or school calendar does not exist.")
        assert row is not None
        return school_enrollment_from_row(row)


def delete_school_enrollment(
    school_enrollment_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> None:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        read_education_record_for_write(
            session,
            table="school_enrollments",
            record_id=school_enrollment_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_ENROLLMENT_SELECT_COLUMNS,
            resource="School enrollment",
        )
        execute_sql(
            session,
            "DELETE FROM school_enrollments WHERE id = %s AND tenant_id = %s",
            (school_enrollment_id, tenant_id),
        )
        session.commit()


def set_school_enrollment_status(
    school_enrollment_id: str,
    *,
    status_value: str,
    timestamp_column: str | None,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEnrollmentPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        read_education_record_for_write(
            session,
            table="school_enrollments",
            record_id=school_enrollment_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_ENROLLMENT_SELECT_COLUMNS,
            resource="School enrollment",
        )
        timestamp_assignment = f", {timestamp_column} = COALESCE({timestamp_column}, now())" if timestamp_column else ""
        row = fetch_one(
            session,
            f"""
            UPDATE school_enrollments
            SET status = %s{timestamp_assignment}, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {SCHOOL_ENROLLMENT_SELECT_COLUMNS}
            """,
            (status_value, school_enrollment_id, tenant_id),
        )
        session.commit()
        assert row is not None
        return school_enrollment_from_row(row)


def list_school_enrollments_filtered(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
    person_id: str | None = None,
    calendar_id: str | None = None,
    school_id: str | None = None,
    school_year_id: str | None = None,
) -> list[SchoolEnrollmentPublic]:
    clauses = ["se.tenant_id = ANY(%s)"]
    params: list[object] = []
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        params.append(tenant_scope_ids)
        if person_id:
            clauses.append("se.person_id = %s")
            params.append(person_id)
        if calendar_id:
            clauses.append("se.calendar_id = %s")
            params.append(calendar_id)
        if school_id:
            clauses.append("sc.school_id = %s")
            params.append(school_id)
        if school_year_id:
            clauses.append("sc.calendar_id = %s")
            params.append(school_year_id)
        where_clause = " AND ".join(clauses)
        return [
            school_enrollment_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT se.id, se.tenant_id, se.person_id, se.calendar_id, se.status,
                    se.withdrawn_at, se.graduated_at, se.transferred_at, se.created_at
                FROM school_enrollments se
                JOIN school_calendars sc ON sc.id = se.calendar_id
                WHERE {where_clause}
                ORDER BY se.created_at DESC
                """,
                tuple(params),
            )
        ]
