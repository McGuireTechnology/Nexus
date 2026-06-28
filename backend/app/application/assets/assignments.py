from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
)
from backend.app.domain.assets import AssetAssignmentCreate, AssetAssignmentPublic
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import asset_assignment_from_row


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
                """
                SELECT id, tenant_id, asset_id, person_id, location_id, start_date, end_date, created_at
                FROM asset_assignments
                WHERE tenant_id = ANY(%s)
                ORDER BY start_date DESC, created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_asset_assignment(
    assignment: AssetAssignmentCreate,
    *,
    current_user: UserPublic,
) -> AssetAssignmentPublic:
    if bool(assignment.person_id) == bool(assignment.location_id):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Assignment requires exactly one person or location.",
        )

    if assignment.end_date and assignment.end_date < assignment.start_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End date must be on or after start date.",
        )

    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="assets",
            record_id=assignment.asset_id,
            tenant_id=current_user.tenant_id,
            missing_message="Asset does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=assignment.person_id,
            tenant_id=current_user.tenant_id,
            missing_message="Person does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="locations",
            record_id=assignment.location_id,
            tenant_id=current_user.tenant_id,
            missing_message="Location does not exist.",
            include_root_shared=True,
        )

        created_assignment_row = None
        try:
            created_assignment_row = fetch_one(
                session,
                """
                INSERT INTO asset_assignments (
                    id, tenant_id, asset_id, person_id, location_id, start_date, end_date
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id, tenant_id, asset_id, person_id, location_id, start_date, end_date, created_at
                """,
                (
                    generate_ulid(),
                    current_user.tenant_id,
                    assignment.asset_id,
                    assignment.person_id,
                    assignment.location_id,
                    assignment.start_date,
                    assignment.end_date,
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
