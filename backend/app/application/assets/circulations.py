from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
)
from backend.app.domain.assets import AssetCirculationCreate, AssetCirculationPublic
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import asset_circulation_from_row


def list_asset_circulations(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[AssetCirculationPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            asset_circulation_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT
                    id,
                    tenant_id,
                    asset_id,
                    circulation_type,
                    person_id,
                    location_id,
                    occurred_at,
                    notes,
                    created_at
                FROM asset_circulations
                WHERE tenant_id = ANY(%s)
                ORDER BY occurred_at DESC, created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_asset_circulation(
    circulation: AssetCirculationCreate,
    *,
    current_user: UserPublic,
) -> AssetCirculationPublic:
    person_required = circulation.circulation_type in {
        "issued_to_person",
        "returned_from_person",
    }
    location_required = circulation.circulation_type in {
        "moved_to_location",
        "received_at_location",
        "location_confirmation",
    }

    if person_required and not circulation.person_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="This circulation type requires a person.",
        )

    if location_required and not circulation.location_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="This circulation type requires a location.",
        )

    occurred_at = circulation.occurred_at or datetime.now(timezone.utc)

    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="assets",
            record_id=circulation.asset_id,
            tenant_id=current_user.current_tenant_id,
            missing_message="Asset does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=circulation.person_id,
            tenant_id=current_user.current_tenant_id,
            missing_message="Person does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="locations",
            record_id=circulation.location_id,
            tenant_id=current_user.current_tenant_id,
            missing_message="Location does not exist.",
            include_root_shared=True,
        )

        created_circulation_row = None
        try:
            created_circulation_row = fetch_one(
                session,
                """
                INSERT INTO asset_circulations (
                    id,
                    tenant_id,
                    asset_id,
                    circulation_type,
                    person_id,
                    location_id,
                    occurred_at,
                    notes
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING
                    id,
                    tenant_id,
                    asset_id,
                    circulation_type,
                    person_id,
                    location_id,
                    occurred_at,
                    notes,
                    created_at
                """,
                (
                    generate_ulid(),
                    current_user.current_tenant_id,
                    circulation.asset_id,
                    circulation.circulation_type,
                    circulation.person_id,
                    circulation.location_id,
                    occurred_at,
                    circulation.notes.strip() if circulation.notes else None,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Asset, person, or location does not exist.",
                check_message="Circulation type is not supported.",
            )

        assert created_circulation_row is not None
        return asset_circulation_from_row(created_circulation_row)
