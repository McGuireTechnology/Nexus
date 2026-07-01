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
    AssetManufacturerCreate,
    AssetManufacturerPublic,
    AssetModelCreate,
    AssetModelPublic,
    AssetModelUpdate,
    AssetTypeCreate,
    AssetTypePublic,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import (
    asset_manufacturer_from_row,
    asset_model_from_row,
    asset_type_from_row,
)


def list_asset_manufacturers(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[AssetManufacturerPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            asset_manufacturer_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, created_at
                FROM asset_manufacturers
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_asset_manufacturer(
    asset_manufacturer: AssetManufacturerCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> AssetManufacturerPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        created_asset_manufacturer_row = None
        try:
            created_asset_manufacturer_row = fetch_one(
                session,
                """
                INSERT INTO asset_manufacturers (id, tenant_id, name)
                VALUES (%s, %s, %s)
                RETURNING id, tenant_id, name, created_at
                """,
                (generate_ulid(), tenant_id, asset_manufacturer.name.strip()),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset manufacturer with that name already exists.",
            )

        assert created_asset_manufacturer_row is not None
        return asset_manufacturer_from_row(created_asset_manufacturer_row)


def update_asset_manufacturer(
    manufacturer_id: str,
    asset_manufacturer: AssetManufacturerCreate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> AssetManufacturerPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        existing_asset_manufacturer_row = fetch_one(
            session,
            """
            SELECT id, tenant_id
            FROM asset_manufacturers
            WHERE id = %s
            """,
            (manufacturer_id,),
        )
        if not existing_asset_manufacturer_row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Asset manufacturer not found.",
            )
        if str(existing_asset_manufacturer_row["tenant_id"]) != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this asset manufacturer.",
            )

        updated_asset_manufacturer_row = None
        try:
            updated_asset_manufacturer_row = fetch_one(
                session,
                """
                UPDATE asset_manufacturers
                SET name = %s
                WHERE id = %s AND tenant_id = %s
                RETURNING id, tenant_id, name, created_at
                """,
                (asset_manufacturer.name.strip(), manufacturer_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset manufacturer with that name already exists.",
            )

        assert updated_asset_manufacturer_row is not None
        return asset_manufacturer_from_row(updated_asset_manufacturer_row)


def delete_asset_manufacturer(
    manufacturer_id: str,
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

        row = fetch_one(
            session,
            """
            SELECT id, tenant_id
            FROM asset_manufacturers
            WHERE id = %s
            """,
            (manufacturer_id,),
        )
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Asset manufacturer not found.",
            )
        if str(row["tenant_id"]) != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this asset manufacturer.",
            )

        try:
            execute_sql(
                session,
                """
                DELETE FROM asset_manufacturers
                WHERE id = %s AND tenant_id = %s
                """,
                (manufacturer_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Asset manufacturer cannot be deleted while referenced by other records.",
            )


def list_asset_types(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[AssetTypePublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            asset_type_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, end_of_support_label, created_at
                FROM asset_types
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_asset_type(
    asset_type: AssetTypeCreate,
    *,
    current_user: UserPublic,
) -> AssetTypePublic:
    with get_session() as session:
        created_asset_type_row = None
        try:
            created_asset_type_row = fetch_one(
                session,
                """
                INSERT INTO asset_types (id, tenant_id, name, end_of_support_label)
                VALUES (%s, %s, %s, %s)
                RETURNING id, tenant_id, name, end_of_support_label, created_at
                """,
                (
                    generate_ulid(),
                    current_user.current_tenant_id,
                    asset_type.name.strip(),
                    asset_type.end_of_support_label.strip() if asset_type.end_of_support_label else None,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset type with that name already exists.",
            )

        assert created_asset_type_row is not None
        return asset_type_from_row(created_asset_type_row)


def list_asset_models(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[AssetModelPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            asset_model_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, tracking_type, asset_type_id, manufacturer_id, end_of_support, created_at
                FROM asset_models
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_asset_model(
    asset_model: AssetModelCreate,
    *,
    current_user: UserPublic,
) -> AssetModelPublic:
    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="asset_types",
            record_id=asset_model.asset_type_id,
            tenant_id=current_user.current_tenant_id,
            missing_message="Asset type does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="asset_manufacturers",
            record_id=asset_model.manufacturer_id,
            tenant_id=current_user.current_tenant_id,
            missing_message="Asset manufacturer does not exist.",
            include_root_shared=True,
        )

        created_asset_model_row = None
        try:
            created_asset_model_row = fetch_one(
                session,
                """
                INSERT INTO asset_models (
                    id,
                    tenant_id,
                    asset_type_id,
                    manufacturer_id,
                    name,
                    tracking_type,
                    end_of_support
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id, tenant_id, name, tracking_type, asset_type_id, manufacturer_id, end_of_support, created_at
                """,
                (
                    generate_ulid(),
                    current_user.current_tenant_id,
                    asset_model.asset_type_id,
                    asset_model.manufacturer_id,
                    asset_model.name.strip(),
                    asset_model.tracking_type,
                    asset_model.end_of_support,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset model with that name already exists.",
                foreign_key_message="Asset type or asset manufacturer does not exist.",
            )

        assert created_asset_model_row is not None
        return asset_model_from_row(created_asset_model_row)


def update_asset_model(
    model_id: str,
    asset_model: AssetModelUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> AssetModelPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)

        existing_asset_model_row = fetch_one(
            session,
            """
            SELECT id, tenant_id
            FROM asset_models
            WHERE id = %s
            """,
            (model_id,),
        )
        if not existing_asset_model_row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Asset model not found.",
            )
        if str(existing_asset_model_row["tenant_id"]) != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Selected tenant filter does not match this asset model.",
            )

        ensure_tenant_record_exists(
            session,
            table="asset_types",
            record_id=asset_model.asset_type_id,
            tenant_id=tenant_id,
            missing_message="Asset type does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="asset_manufacturers",
            record_id=asset_model.manufacturer_id,
            tenant_id=tenant_id,
            missing_message="Asset manufacturer does not exist.",
            include_root_shared=True,
        )

        updated_asset_model_row = None
        try:
            updated_asset_model_row = fetch_one(
                session,
                """
                UPDATE asset_models
                SET
                    asset_type_id = %s,
                    manufacturer_id = %s,
                    name = %s,
                    tracking_type = %s,
                    end_of_support = %s
                WHERE id = %s AND tenant_id = %s
                RETURNING id, tenant_id, name, tracking_type, asset_type_id, manufacturer_id, end_of_support, created_at
                """,
                (
                    asset_model.asset_type_id,
                    asset_model.manufacturer_id,
                    asset_model.name.strip(),
                    asset_model.tracking_type,
                    asset_model.end_of_support,
                    model_id,
                    tenant_id,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="An asset model with that name already exists.",
                foreign_key_message="Asset type or asset manufacturer does not exist.",
            )

        assert updated_asset_model_row is not None
        return asset_model_from_row(updated_asset_model_row)
