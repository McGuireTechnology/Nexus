from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.core.config import ROOT_TENANT_ID
from backend.app.domain.schools import (
    SchoolEmploymentAssignmentCreate,
    SchoolEmploymentAssignmentPublic,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import school_employment_assignment_from_row


def list_school_employment_assignments(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[SchoolEmploymentAssignmentPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            school_employment_assignment_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, person_id, school_id, start_date, end_date, created_at
                FROM school_employment_assignments
                WHERE tenant_id = ANY(%s)
                ORDER BY start_date DESC, created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_school_employment_assignment(
    school_employment_assignment: SchoolEmploymentAssignmentCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEmploymentAssignmentPublic:
    if (
        school_employment_assignment.end_date
        and school_employment_assignment.end_date < school_employment_assignment.start_date
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End date must be on or after start date.",
        )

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
            record_id=school_employment_assignment.person_id,
            tenant_id=tenant_id,
            missing_message="Person does not exist.",
            include_root_shared=True,
        )
        person_employment = fetch_one(
            session,
            """
            SELECT id
            FROM school_employments
            WHERE tenant_id = ANY(%s) AND person_id = %s
            ORDER BY created_at DESC
            LIMIT 1
            """,
            ([tenant_id, ROOT_TENANT_ID], school_employment_assignment.person_id),
        )
        if not person_employment:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Person must have a school employment before assignment.",
            )
        ensure_tenant_record_exists(
            session,
            table="schools",
            record_id=school_employment_assignment.school_id,
            tenant_id=tenant_id,
            missing_message="School does not exist.",
            include_root_shared=True,
        )

        created_school_employment_assignment_row = None
        try:
            created_school_employment_assignment_row = fetch_one(
                session,
                """
                INSERT INTO school_employment_assignments (
                    id, tenant_id, person_id, school_id, start_date, end_date
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, tenant_id, person_id, school_id, start_date, end_date, created_at
                """,
                (
                    generate_ulid(),
                    tenant_id,
                    school_employment_assignment.person_id,
                    school_employment_assignment.school_id,
                    school_employment_assignment.start_date,
                    school_employment_assignment.end_date,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Person or school does not exist.",
                check_message="End date must be on or after start date.",
            )

        assert created_school_employment_assignment_row is not None
        return school_employment_assignment_from_row(created_school_employment_assignment_row)