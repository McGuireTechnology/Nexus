from fastapi import HTTPException, status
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
from backend.app.core.config import ROOT_TENANT_ID
from backend.app.domain.schools import (
    SchoolEmploymentAssignmentCreate,
    SchoolEmploymentAssignmentPublic,
    SchoolEmploymentAssignmentUpdate,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import school_employment_assignment_from_row


SCHOOL_EMPLOYMENT_ASSIGNMENT_SELECT_COLUMNS = """
id, tenant_id, person_id, school_id, start_date, end_date, status, created_at
"""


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
                f"""
                SELECT {SCHOOL_EMPLOYMENT_ASSIGNMENT_SELECT_COLUMNS}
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
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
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
                RETURNING id, tenant_id, person_id, school_id, start_date, end_date, status, created_at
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


def read_school_employment_assignment(
    assignment_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEmploymentAssignmentPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            f"""
            SELECT {SCHOOL_EMPLOYMENT_ASSIGNMENT_SELECT_COLUMNS}
            FROM school_employment_assignments
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (assignment_id, tenant_scope_ids),
        )
        if not row:
            raise education_not_found("School employment assignment")
        return school_employment_assignment_from_row(row)


def update_school_employment_assignment(
    assignment_id: str,
    assignment: SchoolEmploymentAssignmentUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEmploymentAssignmentPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = read_education_record_for_write(
            session,
            table="school_employment_assignments",
            record_id=assignment_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_EMPLOYMENT_ASSIGNMENT_SELECT_COLUMNS,
            resource="School employment assignment",
        )
        person_id = assignment.person_id or existing["person_id"]
        school_id = assignment.school_id or existing["school_id"]
        start_date = assignment.start_date or existing["start_date"]
        provided_fields = getattr(assignment, "model_fields_set", getattr(assignment, "__fields_set__", set()))
        end_date = assignment.end_date if "end_date" in provided_fields else existing["end_date"]
        if end_date and end_date < start_date:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="End date must be on or after start date.",
            )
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
            table="schools",
            record_id=school_id,
            tenant_id=tenant_id,
            missing_message="School does not exist.",
            include_root_shared=True,
        )
        try:
            row = fetch_one(
                session,
                f"""
                UPDATE school_employment_assignments
                SET person_id = %s, school_id = %s, start_date = %s, end_date = %s,
                    updated_at = now()
                WHERE id = %s AND tenant_id = %s
                RETURNING {SCHOOL_EMPLOYMENT_ASSIGNMENT_SELECT_COLUMNS}
                """,
                (person_id, school_id, start_date, end_date, assignment_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Person or school does not exist.",
                check_message="End date must be on or after start date.",
            )
        assert row is not None
        return school_employment_assignment_from_row(row)


def delete_school_employment_assignment(
    assignment_id: str,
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
            table="school_employment_assignments",
            record_id=assignment_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_EMPLOYMENT_ASSIGNMENT_SELECT_COLUMNS,
            resource="School employment assignment",
        )
        execute_sql(
            session,
            "DELETE FROM school_employment_assignments WHERE id = %s AND tenant_id = %s",
            (assignment_id, tenant_id),
        )
        session.commit()


def set_school_employment_assignment_status(
    assignment_id: str,
    *,
    status_value: str,
    close_end_date: bool,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEmploymentAssignmentPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        read_education_record_for_write(
            session,
            table="school_employment_assignments",
            record_id=assignment_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_EMPLOYMENT_ASSIGNMENT_SELECT_COLUMNS,
            resource="School employment assignment",
        )
        end_date_assignment = ", end_date = COALESCE(end_date, CURRENT_DATE)" if close_end_date else ""
        row = fetch_one(
            session,
            f"""
            UPDATE school_employment_assignments
            SET status = %s{end_date_assignment}, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {SCHOOL_EMPLOYMENT_ASSIGNMENT_SELECT_COLUMNS}
            """,
            (status_value, assignment_id, tenant_id),
        )
        session.commit()
        assert row is not None
        return school_employment_assignment_from_row(row)


def list_school_employment_assignments_filtered(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
    person_id: str | None = None,
    school_id: str | None = None,
    school_calendar_id: str | None = None,
    school_employment_id: str | None = None,
) -> list[SchoolEmploymentAssignmentPublic]:
    clauses = ["sea.tenant_id = ANY(%s)"]
    params: list[object] = []
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        params.append(tenant_scope_ids)
        if school_employment_id:
            employment = fetch_one(
                session,
                "SELECT person_id FROM school_employments WHERE id = %s AND tenant_id = ANY(%s)",
                (school_employment_id, tenant_scope_ids),
            )
            if not employment:
                raise education_not_found("School employment")
            person_id = str(employment["person_id"])
        if person_id:
            clauses.append("sea.person_id = %s")
            params.append(person_id)
        if school_id:
            clauses.append("sea.school_id = %s")
            params.append(school_id)
        if school_calendar_id:
            clauses.append("sc.id = %s")
            params.append(school_calendar_id)
        join_clause = (
            "JOIN school_calendars sc ON sc.school_id = sea.school_id"
            if school_calendar_id
            else ""
        )
        where_clause = " AND ".join(clauses)
        return [
            school_employment_assignment_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT sea.id, sea.tenant_id, sea.person_id, sea.school_id, sea.start_date,
                    sea.end_date, sea.status, sea.created_at
                FROM school_employment_assignments sea
                {join_clause}
                WHERE {where_clause}
                ORDER BY sea.start_date DESC, sea.created_at DESC
                """,
                tuple(params),
            )
        ]
