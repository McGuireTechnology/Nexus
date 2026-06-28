from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.domain.schools import SchoolYearCreate, SchoolYearPublic
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import school_year_from_row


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
                SELECT id, tenant_id, name, start_date, end_date, created_at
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
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        created_school_year_row = None
        try:
            created_school_year_row = fetch_one(
                session,
                """
                INSERT INTO school_years (id, tenant_id, name, start_date, end_date)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, tenant_id, name, start_date, end_date, created_at
                """,
                (
                    generate_ulid(),
                    tenant_id,
                    school_year.name.strip(),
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