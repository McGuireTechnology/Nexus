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
from backend.app.domain.schools import SchoolCreate, SchoolPublic, SchoolUpdate
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.keys import object_key
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import school_from_row


SCHOOL_SELECT_COLUMNS = "id, tenant_id, name, key, archived_at, created_at"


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
                SELECT {SCHOOL_SELECT_COLUMNS}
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
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        created_school_row = None
        try:
            created_school_row = fetch_one(
                session,
                """
                INSERT INTO schools (id, tenant_id, name, key)
                VALUES (%s, %s, %s, %s)
                RETURNING {SCHOOL_SELECT_COLUMNS}
                """,
                (generate_ulid(), tenant_id, school.name.strip(), object_key(school.key, school.name)),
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


def read_school(
    school_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            f"""
            SELECT {SCHOOL_SELECT_COLUMNS}
            FROM schools
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (school_id, tenant_scope_ids),
        )
        if not row:
            raise education_not_found("School")
        return school_from_row(row)


def update_school(
    school_id: str,
    school: SchoolUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = read_education_record_for_write(
            session,
            table="schools",
            record_id=school_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_SELECT_COLUMNS,
            resource="School",
        )
        name = school.name.strip() if school.name is not None else existing["name"]
        key = object_key(school.key, name) if school.key is not None else existing["key"]
        try:
            row = fetch_one(
                session,
                f"""
                UPDATE schools
                SET name = %s, key = %s, updated_at = now()
                WHERE id = %s AND tenant_id = %s
                RETURNING {SCHOOL_SELECT_COLUMNS}
                """,
                (name, key, school_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(exc, unique_message="A school with that name already exists.")
        assert row is not None
        return school_from_row(row)


def delete_school(
    school_id: str,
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
            table="schools",
            record_id=school_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_SELECT_COLUMNS,
            resource="School",
        )
        try:
            execute_sql(session, "DELETE FROM schools WHERE id = %s AND tenant_id = %s", (school_id, tenant_id))
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="School cannot be deleted while referenced by other records.",
            )


def set_school_archived(
    school_id: str,
    *,
    archived: bool,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        read_education_record_for_write(
            session,
            table="schools",
            record_id=school_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_SELECT_COLUMNS,
            resource="School",
        )
        archived_expression = "COALESCE(archived_at, now())" if archived else "NULL"
        row = fetch_one(
            session,
            f"""
            UPDATE schools
            SET archived_at = {archived_expression}, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {SCHOOL_SELECT_COLUMNS}
            """,
            (school_id, tenant_id),
        )
        session.commit()
        assert row is not None
        return school_from_row(row)
