from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.domain.schools import SchoolCreate, SchoolPublic
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import school_from_row


def list_schools(*, tenant_filter: str | None, current_user: UserPublic) -> list[SchoolPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            school_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, created_at
                FROM schools
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_school(
    school: SchoolCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        created_school_row = None
        try:
            created_school_row = fetch_one(
                session,
                """
                INSERT INTO schools (id, tenant_id, name)
                VALUES (%s, %s, %s)
                RETURNING id, tenant_id, name, created_at
                """,
                (generate_ulid(), tenant_id, school.name.strip()),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A school with that name already exists.",
            )

        assert created_school_row is not None
        return school_from_row(created_school_row)