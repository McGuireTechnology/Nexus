from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
)
from backend.app.domain.assets import AssetRepairCreate, AssetRepairPublic
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import asset_repair_from_row

MAINTENANCE_SERVICE_PROJECT_ID = "00000000000000000000000002"


def _normalize_datetime(value: datetime | None) -> datetime | None:
    if value and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def list_asset_repairs(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[AssetRepairPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            asset_repair_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT
                    ar.id,
                    ar.issue_id,
                    ar.tenant_id,
                    ar.asset_id,
                    i.title,
                    i.description,
                    ar.location_id,
                    i.status,
                    i.priority,
                    i.opened_at AS reported_at,
                    i.closed_at AS resolved_at,
                    ar.created_at
                FROM asset_repairs
                AS ar
                JOIN issues AS i ON i.id = ar.issue_id
                WHERE ar.tenant_id = ANY(%s)
                ORDER BY i.opened_at DESC, ar.created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_asset_repair(
    repair: AssetRepairCreate,
    *,
    current_user: UserPublic,
) -> AssetRepairPublic:
    reported_at = _normalize_datetime(repair.reported_at) or datetime.now(timezone.utc)
    resolved_at = _normalize_datetime(repair.resolved_at)

    if resolved_at and resolved_at < reported_at:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Resolved time must be at or after reported time.",
        )

    if repair.status == "resolved" and not resolved_at:
        resolved_at = datetime.now(timezone.utc)

    if resolved_at and repair.status != "resolved":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Resolved time requires status resolved.",
        )

    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="assets",
            record_id=repair.asset_id,
            tenant_id=current_user.current_tenant_id,
            missing_message="Asset does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="locations",
            record_id=repair.location_id,
            tenant_id=current_user.current_tenant_id,
            missing_message="Location does not exist.",
            include_root_shared=True,
        )

        created_repair_row = None
        try:
            issue_id = generate_ulid()
            repair_id = generate_ulid()
            fetch_one(
                session,
                """
                INSERT INTO issues (
                    id,
                    tenant_id,
                    project_id,
                    issue_type,
                    title,
                    description,
                    status,
                    priority,
                    opened_at,
                    closed_at
                )
                VALUES (%s, %s, %s, 'repair', %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    issue_id,
                    current_user.current_tenant_id,
                    MAINTENANCE_SERVICE_PROJECT_ID,
                    repair.title.strip(),
                    repair.description.strip() if repair.description else None,
                    repair.status,
                    repair.priority,
                    reported_at,
                    resolved_at,
                ),
            )
            created_repair_row = fetch_one(
                session,
                """
                INSERT INTO asset_repairs (
                    id,
                    issue_id,
                    tenant_id,
                    asset_id,
                    title,
                    description,
                    location_id,
                    status,
                    priority,
                    reported_at,
                    resolved_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING
                    id,
                    issue_id,
                    tenant_id,
                    asset_id,
                    title,
                    description,
                    location_id,
                    status,
                    priority,
                    reported_at,
                    resolved_at,
                    created_at
                """,
                (
                    repair_id,
                    issue_id,
                    current_user.current_tenant_id,
                    repair.asset_id,
                    repair.title.strip(),
                    repair.description.strip() if repair.description else None,
                    repair.location_id,
                    repair.status,
                    repair.priority,
                    reported_at,
                    resolved_at,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Asset or location does not exist.",
                check_message="Repair values are invalid.",
            )

        assert created_repair_row is not None
        return asset_repair_from_row(created_repair_row)
