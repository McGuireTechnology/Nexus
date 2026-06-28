from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.domain.schools import SchoolEnrollmentCreate, SchoolEnrollmentPublic
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import school_enrollment_from_row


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
                """
                SELECT id, tenant_id, person_id, calendar_id, created_at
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
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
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
                RETURNING id, tenant_id, person_id, calendar_id, created_at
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