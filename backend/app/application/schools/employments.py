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
from backend.app.domain.schools import (
    SchoolEmploymentCreate,
    SchoolEmploymentPublic,
    SchoolEmploymentUpdate,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import school_employment_from_row


SCHOOL_EMPLOYMENT_SELECT_COLUMNS = "id, tenant_id, person_id, start_date, end_date, status, created_at"


def list_school_employments(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[SchoolEmploymentPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            school_employment_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {SCHOOL_EMPLOYMENT_SELECT_COLUMNS}
                FROM school_employments
                WHERE tenant_id = ANY(%s)
                ORDER BY start_date DESC, created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_school_employment(
    school_employment: SchoolEmploymentCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEmploymentPublic:
    if school_employment.end_date and school_employment.end_date < school_employment.start_date:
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
            record_id=school_employment.person_id,
            tenant_id=tenant_id,
            missing_message="Person does not exist.",
            include_root_shared=True,
        )

        created_school_employment_row = None
        try:
            created_school_employment_row = fetch_one(
                session,
                """
                INSERT INTO school_employments (id, tenant_id, person_id, start_date, end_date)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, tenant_id, person_id, start_date, end_date, status, created_at
                """,
                (
                    generate_ulid(),
                    tenant_id,
                    school_employment.person_id,
                    school_employment.start_date,
                    school_employment.end_date,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Person does not exist.",
                check_message="End date must be on or after start date.",
            )

        assert created_school_employment_row is not None
        return school_employment_from_row(created_school_employment_row)


def read_school_employment(
    school_employment_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEmploymentPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            f"""
            SELECT {SCHOOL_EMPLOYMENT_SELECT_COLUMNS}
            FROM school_employments
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (school_employment_id, tenant_scope_ids),
        )
        if not row:
            raise education_not_found("School employment")
        return school_employment_from_row(row)


def update_school_employment(
    school_employment_id: str,
    school_employment: SchoolEmploymentUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEmploymentPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = read_education_record_for_write(
            session,
            table="school_employments",
            record_id=school_employment_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_EMPLOYMENT_SELECT_COLUMNS,
            resource="School employment",
        )
        person_id = school_employment.person_id or existing["person_id"]
        start_date = school_employment.start_date or existing["start_date"]
        provided_fields = getattr(
            school_employment,
            "model_fields_set",
            getattr(school_employment, "__fields_set__", set()),
        )
        end_date = (
            school_employment.end_date
            if "end_date" in provided_fields
            else existing["end_date"]
        )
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
        try:
            row = fetch_one(
                session,
                f"""
                UPDATE school_employments
                SET person_id = %s, start_date = %s, end_date = %s, updated_at = now()
                WHERE id = %s AND tenant_id = %s
                RETURNING {SCHOOL_EMPLOYMENT_SELECT_COLUMNS}
                """,
                (person_id, start_date, end_date, school_employment_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Person does not exist.",
                check_message="End date must be on or after start date.",
            )
        assert row is not None
        return school_employment_from_row(row)


def delete_school_employment(
    school_employment_id: str,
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
            table="school_employments",
            record_id=school_employment_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_EMPLOYMENT_SELECT_COLUMNS,
            resource="School employment",
        )
        execute_sql(
            session,
            "DELETE FROM school_employments WHERE id = %s AND tenant_id = %s",
            (school_employment_id, tenant_id),
        )
        session.commit()


def set_school_employment_status(
    school_employment_id: str,
    *,
    status_value: str,
    close_end_date: bool,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolEmploymentPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        read_education_record_for_write(
            session,
            table="school_employments",
            record_id=school_employment_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_EMPLOYMENT_SELECT_COLUMNS,
            resource="School employment",
        )
        end_date_assignment = ", end_date = COALESCE(end_date, CURRENT_DATE)" if close_end_date else ""
        row = fetch_one(
            session,
            f"""
            UPDATE school_employments
            SET status = %s{end_date_assignment}, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {SCHOOL_EMPLOYMENT_SELECT_COLUMNS}
            """,
            (status_value, school_employment_id, tenant_id),
        )
        session.commit()
        assert row is not None
        return school_employment_from_row(row)


def list_school_employments_for_person(
    person_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[SchoolEmploymentPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            school_employment_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {SCHOOL_EMPLOYMENT_SELECT_COLUMNS}
                FROM school_employments
                WHERE person_id = %s AND tenant_id = ANY(%s)
                ORDER BY start_date DESC, created_at DESC
                """,
                (person_id, tenant_scope_ids),
            )
        ]
