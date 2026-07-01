from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
)
from backend.app.domain.locations import (
    LocationCreate,
    LocationPublic,
    LocationTypeCreate,
    LocationTypePublic,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import location_from_row, location_type_from_row


def list_location_types(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[LocationTypePublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            location_type_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, name, created_at
                FROM location_types
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_location_type(
    location_type: LocationTypeCreate,
    *,
    current_user: UserPublic,
) -> LocationTypePublic:
    with get_session() as session:
        created_location_type_row = None
        try:
            created_location_type_row = fetch_one(
                session,
                """
                INSERT INTO location_types (id, tenant_id, name)
                VALUES (%s, %s, %s)
                RETURNING id, tenant_id, name, created_at
                """,
                (generate_ulid(), current_user.current_tenant_id, location_type.name.strip()),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A location type with that name already exists.",
            )

        assert created_location_type_row is not None
        return location_type_from_row(created_location_type_row)


def list_locations(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[LocationPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            location_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, parent_id, name, type_id, created_at
                FROM locations
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_location(
    location: LocationCreate,
    *,
    current_user: UserPublic,
) -> LocationPublic:
    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="locations",
            record_id=location.parent_id,
            tenant_id=current_user.current_tenant_id,
            missing_message="Parent location does not exist.",
            include_root_shared=True,
        )
        ensure_tenant_record_exists(
            session,
            table="location_types",
            record_id=location.type_id,
            tenant_id=current_user.current_tenant_id,
            missing_message="Location type does not exist.",
            include_root_shared=True,
        )

        created_location_row = None
        try:
            created_location_row = fetch_one(
                session,
                """
                INSERT INTO locations (id, tenant_id, parent_id, name, type_id)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, tenant_id, parent_id, name, type_id, created_at
                """,
                (
                    generate_ulid(),
                    current_user.current_tenant_id,
                    location.parent_id,
                    location.name.strip(),
                    location.type_id,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Parent location or location type does not exist.",
            )

        assert created_location_row is not None
        return location_from_row(created_location_row)
