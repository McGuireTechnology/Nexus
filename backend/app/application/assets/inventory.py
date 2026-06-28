from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.core.config import ROOT_TENANT_ID
from backend.app.domain.assets import AssetCreate, AssetPublic, AssetUpdate
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import asset_from_row


def list_assets(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[AssetPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            asset_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, model_id, name, serial_number, quantity, created_at
                FROM assets
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_asset(
    asset: AssetCreate,
    *,
    current_user: UserPublic,
) -> AssetPublic:
    with get_session() as session:
        asset_model = fetch_one(
            session,
            """
            SELECT tracking_type
            FROM asset_models
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (asset.model_id, [current_user.tenant_id, ROOT_TENANT_ID]),
        )

        if not asset_model:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Asset model does not exist.",
            )

        serial_number = asset.serial_number.strip() if asset.serial_number else None
        quantity = asset.quantity

        if asset_model["tracking_type"] == "serialized":
            if not serial_number:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Serialized assets require a serial number.",
                )
            quantity = 1
        else:
            serial_number = None

        created_asset_row = None
        try:
            created_asset_row = fetch_one(
                session,
                """
                INSERT INTO assets (id, tenant_id, model_id, name, serial_number, quantity)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, tenant_id, model_id, name, serial_number, quantity, created_at
                """,
                (
                    generate_ulid(),
                    current_user.tenant_id,
                    asset.model_id,
                    asset.name.strip(),
                    serial_number,
                    quantity,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset with that serial number already exists.",
                foreign_key_message="Asset model does not exist.",
            )

        assert created_asset_row is not None
        return asset_from_row(created_asset_row)


def update_asset(
    asset_id: str,
    asset: AssetUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> AssetPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        existing_asset = fetch_one(
            session,
            """
            SELECT id, tenant_id
            FROM assets
            WHERE id = %s
            """,
            (asset_id,),
        )
        if not existing_asset:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Asset not found.",
            )
        if str(existing_asset["tenant_id"]) != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this asset.",
            )

        asset_model = fetch_one(
            session,
            """
            SELECT tracking_type
            FROM asset_models
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (asset.model_id, [tenant_id, ROOT_TENANT_ID]),
        )

        if not asset_model:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Asset model does not exist.",
            )

        serial_number = asset.serial_number.strip() if asset.serial_number else None
        quantity = asset.quantity

        if asset_model["tracking_type"] == "serialized":
            if not serial_number:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Serialized assets require a serial number.",
                )
            quantity = 1
        else:
            serial_number = None

        updated_asset_row = None
        try:
            updated_asset_row = fetch_one(
                session,
                """
                UPDATE assets
                SET model_id = %s, name = %s, serial_number = %s, quantity = %s
                WHERE id = %s AND tenant_id = %s
                RETURNING id, tenant_id, model_id, name, serial_number, quantity, created_at
                """,
                (
                    asset.model_id,
                    asset.name.strip(),
                    serial_number,
                    quantity,
                    asset_id,
                    tenant_id,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset with that serial number already exists.",
                foreign_key_message="Asset model does not exist.",
            )

        assert updated_asset_row is not None
        return asset_from_row(updated_asset_row)
