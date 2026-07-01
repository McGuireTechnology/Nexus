from sqlalchemy.exc import IntegrityError

from backend.app.application.schools.common import (
    education_not_found,
    read_education_record_for_write,
    resolve_education_write_tenant,
)
from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
)
from backend.app.domain.schools import (
    EmploymentAssignmentTypeCreate,
    EmploymentAssignmentTypePublic,
    EmploymentAssignmentTypeUpdate,
    SchoolGradeLevelCreate,
    SchoolGradeLevelPublic,
    SchoolGradeLevelUpdate,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import (
    employment_assignment_type_from_row,
    school_grade_level_from_row,
)


SCHOOL_GRADE_LEVEL_SELECT_COLUMNS = "id, tenant_id, name, sort_order, created_at"
EMPLOYMENT_ASSIGNMENT_TYPE_SELECT_COLUMNS = "id, tenant_id, name, created_at"


def list_school_grade_levels(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[SchoolGradeLevelPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            school_grade_level_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {SCHOOL_GRADE_LEVEL_SELECT_COLUMNS}
                FROM school_grade_levels
                WHERE tenant_id = ANY(%s)
                ORDER BY sort_order ASC, name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_school_grade_level(
    grade_level: SchoolGradeLevelCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolGradeLevelPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        try:
            row = fetch_one(
                session,
                f"""
                INSERT INTO school_grade_levels (id, tenant_id, name, sort_order)
                VALUES (%s, %s, %s, %s)
                RETURNING {SCHOOL_GRADE_LEVEL_SELECT_COLUMNS}
                """,
                (generate_ulid(), tenant_id, grade_level.name.strip(), grade_level.sort_order),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A school grade level with that name already exists.",
            )
        assert row is not None
        return school_grade_level_from_row(row)


def read_school_grade_level(
    grade_level_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolGradeLevelPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            f"""
            SELECT {SCHOOL_GRADE_LEVEL_SELECT_COLUMNS}
            FROM school_grade_levels
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (grade_level_id, tenant_scope_ids),
        )
        if not row:
            raise education_not_found("School grade level")
        return school_grade_level_from_row(row)


def update_school_grade_level(
    grade_level_id: str,
    grade_level: SchoolGradeLevelUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> SchoolGradeLevelPublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = read_education_record_for_write(
            session,
            table="school_grade_levels",
            record_id=grade_level_id,
            tenant_id=tenant_id,
            select_columns=SCHOOL_GRADE_LEVEL_SELECT_COLUMNS,
            resource="School grade level",
        )
        name = grade_level.name.strip() if grade_level.name is not None else existing["name"]
        sort_order = grade_level.sort_order if grade_level.sort_order is not None else existing["sort_order"]
        try:
            row = fetch_one(
                session,
                f"""
                UPDATE school_grade_levels
                SET name = %s, sort_order = %s, updated_at = now()
                WHERE id = %s AND tenant_id = %s
                RETURNING {SCHOOL_GRADE_LEVEL_SELECT_COLUMNS}
                """,
                (name, sort_order, grade_level_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A school grade level with that name already exists.",
            )
        assert row is not None
        return school_grade_level_from_row(row)


def delete_school_grade_level(
    grade_level_id: str,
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
        execute_sql(
            session,
            "DELETE FROM school_grade_levels WHERE id = %s AND tenant_id = %s",
            (grade_level_id, tenant_id),
        )
        session.commit()


def list_employment_assignment_types(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[EmploymentAssignmentTypePublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            employment_assignment_type_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {EMPLOYMENT_ASSIGNMENT_TYPE_SELECT_COLUMNS}
                FROM employment_assignment_types
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_employment_assignment_type(
    assignment_type: EmploymentAssignmentTypeCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> EmploymentAssignmentTypePublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        try:
            row = fetch_one(
                session,
                f"""
                INSERT INTO employment_assignment_types (id, tenant_id, name)
                VALUES (%s, %s, %s)
                RETURNING {EMPLOYMENT_ASSIGNMENT_TYPE_SELECT_COLUMNS}
                """,
                (generate_ulid(), tenant_id, assignment_type.name.strip()),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An employment assignment type with that name already exists.",
            )
        assert row is not None
        return employment_assignment_type_from_row(row)


def read_employment_assignment_type(
    assignment_type_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> EmploymentAssignmentTypePublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            f"""
            SELECT {EMPLOYMENT_ASSIGNMENT_TYPE_SELECT_COLUMNS}
            FROM employment_assignment_types
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (assignment_type_id, tenant_scope_ids),
        )
        if not row:
            raise education_not_found("Employment assignment type")
        return employment_assignment_type_from_row(row)


def update_employment_assignment_type(
    assignment_type_id: str,
    assignment_type: EmploymentAssignmentTypeUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> EmploymentAssignmentTypePublic:
    with get_session() as session:
        tenant_id = resolve_education_write_tenant(
            session,
            tenant_filter=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = read_education_record_for_write(
            session,
            table="employment_assignment_types",
            record_id=assignment_type_id,
            tenant_id=tenant_id,
            select_columns=EMPLOYMENT_ASSIGNMENT_TYPE_SELECT_COLUMNS,
            resource="Employment assignment type",
        )
        name = assignment_type.name.strip() if assignment_type.name is not None else existing["name"]
        try:
            row = fetch_one(
                session,
                f"""
                UPDATE employment_assignment_types
                SET name = %s, updated_at = now()
                WHERE id = %s AND tenant_id = %s
                RETURNING {EMPLOYMENT_ASSIGNMENT_TYPE_SELECT_COLUMNS}
                """,
                (name, assignment_type_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An employment assignment type with that name already exists.",
            )
        assert row is not None
        return employment_assignment_type_from_row(row)


def delete_employment_assignment_type(
    assignment_type_id: str,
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
        execute_sql(
            session,
            "DELETE FROM employment_assignment_types WHERE id = %s AND tenant_id = %s",
            (assignment_type_id, tenant_id),
        )
        session.commit()
