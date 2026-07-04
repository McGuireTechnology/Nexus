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


ASSET_SELECT_COLUMNS = """
id, tenant_id, model_id, project_id, name, serial_number, quantity, status, archived_at,
retired_at, disposed_at, lost_at, stolen_at, created_at
"""


def _asset_not_found() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Asset not found.",
    )


def _read_asset_for_write(session, *, asset_id: str, tenant_id: str):
    row = fetch_one(
        session,
        """
        SELECT id, tenant_id, model_id, project_id, name, serial_number, quantity
        FROM assets
        WHERE id = %s
        """,
        (asset_id,),
    )
    if not row:
        raise _asset_not_found()
    if str(row["tenant_id"]) != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Selected tenant filter does not match this asset.",
        )
    return row


def _validate_asset_values(
    session,
    *,
    tenant_id: str,
    model_id: str,
    serial_number: str | None,
    quantity: int,
) -> tuple[str | None, int]:
    asset_model = fetch_one(
        session,
        """
        SELECT tracking_type
        FROM asset_models
        WHERE id = %s AND tenant_id = ANY(%s)
        """,
        (model_id, [tenant_id, ROOT_TENANT_ID]),
    )

    if not asset_model:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Asset model does not exist.",
        )

    normalized_serial_number = serial_number.strip() if serial_number else None
    normalized_quantity = quantity

    if asset_model["tracking_type"] == "serialized":
        if not normalized_serial_number:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Serialized assets require a serial number.",
            )
        normalized_quantity = 1
    else:
        normalized_serial_number = None

    return normalized_serial_number, normalized_quantity


def _validate_asset_project(
    session,
    *,
    tenant_id: str,
    project_id: str | None,
) -> str | None:
    if not project_id:
        return None

    project = fetch_one(
        session,
        """
        SELECT tenant_id
        FROM projects
        WHERE id = %s AND tenant_id = ANY(%s)
        """,
        (project_id, [tenant_id, ROOT_TENANT_ID]),
    )
    if not project:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Project does not exist for this tenant scope.",
        )
    return project_id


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
                f"""
                SELECT {ASSET_SELECT_COLUMNS}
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
        serial_number, quantity = _validate_asset_values(
            session,
            tenant_id=current_user.current_tenant_id,
            model_id=asset.model_id,
            serial_number=asset.serial_number,
            quantity=asset.quantity,
        )
        project_id = _validate_asset_project(
            session,
            tenant_id=current_user.current_tenant_id,
            project_id=asset.project_id,
        )

        created_asset_row = None
        try:
            created_asset_row = fetch_one(
                session,
                f"""
                INSERT INTO assets (
                    id, tenant_id, model_id, project_id, name, serial_number, quantity
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING {ASSET_SELECT_COLUMNS}
                """,
                (
                    generate_ulid(),
                    current_user.current_tenant_id,
                    asset.model_id,
                    project_id,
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


def read_asset(
    asset_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> AssetPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            f"""
            SELECT {ASSET_SELECT_COLUMNS}
            FROM assets
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (asset_id, tenant_scope_ids),
        )
        if not row:
            raise _asset_not_found()

        return asset_from_row(row)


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

        existing_asset = _read_asset_for_write(session, asset_id=asset_id, tenant_id=tenant_id)
        model_id = asset.model_id or existing_asset["model_id"]
        name = asset.name.strip() if asset.name is not None else existing_asset["name"]
        provided_fields = getattr(asset, "model_fields_set", getattr(asset, "__fields_set__", set()))
        project_id = (
            asset.project_id
            if "project_id" in provided_fields
            else existing_asset["project_id"]
        )
        serial_number = (
            asset.serial_number
            if "serial_number" in provided_fields
            else existing_asset["serial_number"]
        )
        quantity = asset.quantity or existing_asset["quantity"]

        serial_number, quantity = _validate_asset_values(
            session,
            tenant_id=tenant_id,
            model_id=model_id,
            serial_number=serial_number,
            quantity=quantity,
        )
        project_id = _validate_asset_project(
            session,
            tenant_id=tenant_id,
            project_id=project_id,
        )

        updated_asset_row = None
        try:
            updated_asset_row = fetch_one(
                session,
                f"""
                UPDATE assets
                SET model_id = %s,
                    project_id = %s,
                    name = %s,
                    serial_number = %s,
                    quantity = %s,
                    updated_at = now()
                WHERE id = %s AND tenant_id = %s
                RETURNING {ASSET_SELECT_COLUMNS}
                """,
                (
                    model_id,
                    project_id,
                    name,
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


def delete_asset(
    asset_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> None:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        _read_asset_for_write(session, asset_id=asset_id, tenant_id=tenant_id)

        try:
            deleted_row = fetch_one(
                session,
                """
                DELETE FROM assets
                WHERE id = %s AND tenant_id = %s
                RETURNING id
                """,
                (asset_id, tenant_id),
            )
            if not deleted_row:
                raise _asset_not_found()
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Asset cannot be deleted while referenced by other records.",
            )


def set_asset_lifecycle(
    asset_id: str,
    *,
    status_value: str,
    timestamp_column: str,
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
        _read_asset_for_write(session, asset_id=asset_id, tenant_id=tenant_id)

        row = fetch_one(
            session,
            f"""
            UPDATE assets
            SET status = %s,
                {timestamp_column} = COALESCE({timestamp_column}, now()),
                updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {ASSET_SELECT_COLUMNS}
            """,
            (status_value, asset_id, tenant_id),
        )
        session.commit()

        assert row is not None
        return asset_from_row(row)


def restore_asset(
    asset_id: str,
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
        _read_asset_for_write(session, asset_id=asset_id, tenant_id=tenant_id)

        row = fetch_one(
            session,
            f"""
            UPDATE assets
            SET status = 'active',
                archived_at = NULL,
                retired_at = NULL,
                disposed_at = NULL,
                lost_at = NULL,
                stolen_at = NULL,
                updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {ASSET_SELECT_COLUMNS}
            """,
            (asset_id, tenant_id),
        )
        session.commit()

        assert row is not None
        return asset_from_row(row)
