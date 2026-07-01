from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.domain.assets import (
    AssetAssignmentCreate,
    AssetAssignmentPublic,
    AssetAssignmentUpdate,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import asset_assignment_from_row


ASSIGNMENT_SELECT_COLUMNS = """
id, tenant_id, asset_id, person_id, location_id, start_date, end_date, created_at
"""


def _assignment_not_found() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Assignment not found.",
    )


def _validate_assignment_values(
    assignment: AssetAssignmentCreate | AssetAssignmentUpdate,
    *,
    existing_assignment=None,
) -> tuple[str | None, str | None, object, object]:
    provided_fields = getattr(
        assignment,
        "model_fields_set",
        getattr(assignment, "__fields_set__", set()),
    )
    person_id = (
        assignment.person_id
        if "person_id" in provided_fields or existing_assignment is None
        else existing_assignment["person_id"]
    )
    location_id = (
        assignment.location_id
        if "location_id" in provided_fields or existing_assignment is None
        else existing_assignment["location_id"]
    )
    start_date = (
        assignment.start_date
        if assignment.start_date is not None or existing_assignment is None
        else existing_assignment["start_date"]
    )
    end_date = (
        assignment.end_date
        if "end_date" in provided_fields or existing_assignment is None
        else existing_assignment["end_date"]
    )

    if bool(person_id) == bool(location_id):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Assignment requires exactly one person or location.",
        )

    if end_date and start_date and end_date < start_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End date must be on or after start date.",
        )

    return person_id, location_id, start_date, end_date


def _ensure_assignment_references(
    session,
    *,
    tenant_id: str,
    asset_id: str,
    person_id: str | None,
    location_id: str | None,
) -> None:
    ensure_tenant_record_exists(
        session,
        table="assets",
        record_id=asset_id,
        tenant_id=tenant_id,
        missing_message="Asset does not exist.",
        include_root_shared=True,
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
        table="locations",
        record_id=location_id,
        tenant_id=tenant_id,
        missing_message="Location does not exist.",
        include_root_shared=True,
    )


def _read_assignment_for_write(session, *, assignment_id: str, tenant_id: str):
    row = fetch_one(
        session,
        f"""
        SELECT {ASSIGNMENT_SELECT_COLUMNS}
        FROM asset_assignments
        WHERE id = %s
        """,
        (assignment_id,),
    )
    if not row:
        raise _assignment_not_found()
    if str(row["tenant_id"]) != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Selected tenant filter does not match this assignment.",
        )
    return row


def list_asset_assignments(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[AssetAssignmentPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            asset_assignment_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {ASSIGNMENT_SELECT_COLUMNS}
                FROM asset_assignments
                WHERE tenant_id = ANY(%s)
                ORDER BY start_date DESC, created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def list_assignments_for_asset(
    asset_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[AssetAssignmentPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            asset_assignment_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {ASSIGNMENT_SELECT_COLUMNS}
                FROM asset_assignments
                WHERE asset_id = %s
                  AND tenant_id = ANY(%s)
                ORDER BY start_date DESC, created_at DESC
                """,
                (asset_id, tenant_scope_ids),
            )
        ]


def _create_asset_assignment_for_asset_id(
    asset_id: str,
    assignment: AssetAssignmentCreate,
    *,
    current_user: UserPublic,
) -> AssetAssignmentPublic:
    person_id, location_id, start_date, end_date = _validate_assignment_values(assignment)

    with get_session() as session:
        _ensure_assignment_references(
            session,
            tenant_id=current_user.current_tenant_id,
            asset_id=asset_id,
            person_id=person_id,
            location_id=location_id,
        )

        created_assignment_row = None
        try:
            created_assignment_row = fetch_one(
                session,
                f"""
                INSERT INTO asset_assignments (
                    id, tenant_id, asset_id, person_id, location_id, start_date, end_date
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING {ASSIGNMENT_SELECT_COLUMNS}
                """,
                (
                    generate_ulid(),
                    current_user.current_tenant_id,
                    asset_id,
                    person_id,
                    location_id,
                    start_date,
                    end_date,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Asset, person, or location does not exist.",
                check_message="Assignment requires one owner and a valid date range.",
            )

        assert created_assignment_row is not None
        return asset_assignment_from_row(created_assignment_row)


def create_asset_assignment(
    assignment: AssetAssignmentCreate,
    *,
    current_user: UserPublic,
) -> AssetAssignmentPublic:
    return _create_asset_assignment_for_asset_id(
        assignment.asset_id,
        assignment,
        current_user=current_user,
    )


def create_assignment_for_asset(
    asset_id: str,
    assignment: AssetAssignmentCreate,
    *,
    current_user: UserPublic,
) -> AssetAssignmentPublic:
    return _create_asset_assignment_for_asset_id(
        asset_id,
        assignment,
        current_user=current_user,
    )


def read_assignment(
    assignment_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> AssetAssignmentPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            f"""
            SELECT {ASSIGNMENT_SELECT_COLUMNS}
            FROM asset_assignments
            WHERE id = %s
              AND tenant_id = ANY(%s)
            """,
            (assignment_id, tenant_scope_ids),
        )
        if not row:
            raise _assignment_not_found()

        return asset_assignment_from_row(row)


def update_assignment(
    assignment_id: str,
    assignment: AssetAssignmentUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> AssetAssignmentPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing_assignment = _read_assignment_for_write(
            session,
            assignment_id=assignment_id,
            tenant_id=tenant_id,
        )
        person_id, location_id, start_date, end_date = _validate_assignment_values(
            assignment,
            existing_assignment=existing_assignment,
        )
        _ensure_assignment_references(
            session,
            tenant_id=tenant_id,
            asset_id=existing_assignment["asset_id"],
            person_id=person_id,
            location_id=location_id,
        )

        row = fetch_one(
            session,
            f"""
            UPDATE asset_assignments
            SET person_id = %s,
                location_id = %s,
                start_date = %s,
                end_date = %s,
                updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {ASSIGNMENT_SELECT_COLUMNS}
            """,
            (person_id, location_id, start_date, end_date, assignment_id, tenant_id),
        )
        session.commit()

        assert row is not None
        return asset_assignment_from_row(row)


def close_assignment(
    assignment_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> AssetAssignmentPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        _read_assignment_for_write(
            session,
            assignment_id=assignment_id,
            tenant_id=tenant_id,
        )
        row = fetch_one(
            session,
            f"""
            UPDATE asset_assignments
            SET end_date = COALESCE(end_date, CURRENT_DATE),
                updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {ASSIGNMENT_SELECT_COLUMNS}
            """,
            (assignment_id, tenant_id),
        )
        session.commit()

    assert row is not None
    return asset_assignment_from_row(row)
