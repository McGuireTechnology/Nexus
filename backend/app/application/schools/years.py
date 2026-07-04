from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
)
from backend.app.application.schools.common import (
    education_not_found,
    read_education_record_for_write,
    resolve_education_write_tenant,
)
from backend.app.domain.schools import SchoolYearCreate, SchoolYearPublic, SchoolYearUpdate
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.keys import object_key
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import school_year_from_row


SCHOOL_YEAR_SELECT_COLUMNS = "id, tenant_id, name, key, start_date, end_date, archived_at, is_current, created_at"


def list_school_years(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[SchoolYearPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            school_year_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT {SCHOOL_YEAR_SELECT_COLUMNS}
                FROM school_years
                WHERE tenant_id = ANY(%s)
                ORDER BY start_date DESC, name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_school_year(
    school_year: SchoolYearCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolYearPublic:
    if school_year.end < school_year.start:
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
        created_school_year_row = None
        try:
            created_school_year_row = fetch_one(
                session,
                """
                INSERT INTO school_years (id, tenant_id, name, key, start_date, end_date)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING {SCHOOL_YEAR_SELECT_COLUMNS}
                """,
                (
                    generate_ulid(),
                    tenant_id,
                    school_year.name.strip(),
                    object_key(school_year.key, school_year.name),
                    school_year.start,
                    school_year.end,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A school year with that name already exists.",
                check_message="End date must be on or after start date.",
            )

        assert created_school_year_row is not None
        return school_year_from_row(created_school_year_row)


def read_school_year(
    school_year_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolYearPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            f"""
            SELECT {SCHOOL_YEAR_SELECT_COLUMNS}
            FROM school_years
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (school_year_id, tenant_scope_ids),
        )
        if not row:
            raise education_not_found("School year")
        return school_year_from_row(row)


def update_school_year(
    school_year_id: str,
    school_year: SchoolYearUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolYearPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = read_education_record_for_write(
            session,
            table="school_years",
            record_id=school_year_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_YEAR_SELECT_COLUMNS,
            resource="School year",
        )
        name = school_year.name.strip() if school_year.name is not None else existing["name"]
        key = object_key(school_year.key, name) if school_year.key is not None else existing["key"]
        start = school_year.start or existing["start_date"]
        end = school_year.end or existing["end_date"]
        if end < start:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="End date must be on or after start date.",
            )
        try:
            row = fetch_one(
                session,
                f"""
                UPDATE school_years
                SET name = %s, key = %s, start_date = %s, end_date = %s, updated_at = now()
                WHERE id = %s AND tenant_id = %s
                RETURNING {SCHOOL_YEAR_SELECT_COLUMNS}
                """,
                (name, key, start, end, school_year_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A school year with that name already exists.",
                check_message="End date must be on or after start date.",
            )
        assert row is not None
        return school_year_from_row(row)


def delete_school_year(
    school_year_id: str,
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
            table="school_years",
            record_id=school_year_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_YEAR_SELECT_COLUMNS,
            resource="School year",
        )
        try:
            execute_sql(
                session,
                "DELETE FROM school_years WHERE id = %s AND tenant_id = %s",
                (school_year_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="School year cannot be deleted while referenced by other records.",
            )


def set_school_year_archived(
    school_year_id: str,
    *,
    archived: bool,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolYearPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        read_education_record_for_write(
            session,
            table="school_years",
            record_id=school_year_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_YEAR_SELECT_COLUMNS,
            resource="School year",
        )
        archived_expression = "COALESCE(archived_at, now())" if archived else "NULL"
        row = fetch_one(
            session,
            f"""
            UPDATE school_years
            SET archived_at = {archived_expression}, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {SCHOOL_YEAR_SELECT_COLUMNS}
            """,
            (school_year_id, tenant_id),
        )
        session.commit()
        assert row is not None
        return school_year_from_row(row)


def make_school_year_current(
    school_year_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolYearPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        read_education_record_for_write(
            session,
            table="school_years",
            record_id=school_year_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_YEAR_SELECT_COLUMNS,
            resource="School year",
        )
        execute_sql(
            session,
            "UPDATE school_years SET is_current = false, updated_at = now() WHERE tenant_id = %s",
            (tenant_id,),
        )
        row = fetch_one(
            session,
            f"""
            UPDATE school_years
            SET is_current = true, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {SCHOOL_YEAR_SELECT_COLUMNS}
            """,
            (school_year_id, tenant_id),
        )
        session.commit()
        assert row is not None
        return school_year_from_row(row)
