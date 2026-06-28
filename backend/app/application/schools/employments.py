from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.domain.schools import SchoolEmploymentCreate, SchoolEmploymentPublic
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import school_employment_from_row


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
                """
                SELECT id, tenant_id, person_id, start_date, end_date, created_at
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
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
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
                RETURNING id, tenant_id, person_id, start_date, end_date, created_at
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