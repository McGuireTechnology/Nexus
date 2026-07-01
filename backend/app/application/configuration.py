from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.domain.configuration import (
    ConfigurationItemCreate,
    ConfigurationItemPublic,
    ConfigurationItemUpdate,
    ConfigurationRelationshipCreate,
    ConfigurationRelationshipPublic,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import (
    configuration_item_from_row,
    configuration_relationship_from_row,
)


CI_SELECT_COLUMNS = """
id, tenant_id, name, ci_type, description, archived_at, created_at
"""
RELATIONSHIP_SELECT_COLUMNS = """
id, tenant_id, source_ci_id, target_ci_id, relationship_type, created_at
"""


def _ci_not_found() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Configuration item not found.",
    )


def _read_ci_for_write(session, *, ci_id: str, tenant_id: str):
    row = fetch_one(
        session,
        """
        SELECT id, tenant_id, name, ci_type, description
        FROM configuration_items
        WHERE id = %s
        """,
        (ci_id,),
    )
    if not row:
        raise _ci_not_found()
    if str(row["tenant_id"]) != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Selected tenant filter does not match this configuration item.",
        )
    return row


def _ensure_ci_exists_in_tenant(session, *, ci_id: str, tenant_id: str, message: str) -> None:
    row = fetch_one(
        session,
        """
        SELECT id
        FROM configuration_items
        WHERE id = %s AND tenant_id = %s
        """,
        (ci_id, tenant_id),
    )
    if not row:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=message,
        )


def list_configuration_items(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[ConfigurationItemPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            configuration_item_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {CI_SELECT_COLUMNS}
                FROM configuration_items
                WHERE tenant_id = ANY(%s)
                ORDER BY name ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_configuration_item(
    item: ConfigurationItemCreate,
    *,
    current_user: UserPublic,
) -> ConfigurationItemPublic:
    with get_session() as session:
        row = None
        try:
            row = fetch_one(
                session,
                f"""
                INSERT INTO configuration_items (
                    id, tenant_id, name, ci_type, description
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING {CI_SELECT_COLUMNS}
                """,
                (
                    generate_ulid(),
                    current_user.current_tenant_id,
                    item.name.strip(),
                    item.ci_type.strip() if item.ci_type else None,
                    item.description.strip() if item.description else None,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A configuration item with that name already exists.",
                foreign_key_message="Tenant does not exist.",
            )

        assert row is not None
        return configuration_item_from_row(row)


def read_configuration_item(
    ci_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> ConfigurationItemPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        row = fetch_one(
            session,
            f"""
            SELECT {CI_SELECT_COLUMNS}
            FROM configuration_items
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (ci_id, tenant_scope_ids),
        )
        if not row:
            raise _ci_not_found()

        return configuration_item_from_row(row)


def update_configuration_item(
    ci_id: str,
    item: ConfigurationItemUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> ConfigurationItemPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        existing = _read_ci_for_write(session, ci_id=ci_id, tenant_id=tenant_id)
        name = item.name.strip() if item.name is not None else existing["name"]
        ci_type = item.ci_type.strip() if item.ci_type else item.ci_type
        if item.ci_type is None:
            ci_type = existing["ci_type"]
        description = item.description.strip() if item.description else item.description
        if item.description is None:
            description = existing["description"]

        row = None
        try:
            row = fetch_one(
                session,
                f"""
                UPDATE configuration_items
                SET name = %s,
                    ci_type = %s,
                    description = %s,
                    updated_at = now()
                WHERE id = %s AND tenant_id = %s
                RETURNING {CI_SELECT_COLUMNS}
                """,
                (name, ci_type, description, ci_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A configuration item with that name already exists.",
            )

        assert row is not None
        return configuration_item_from_row(row)


def delete_configuration_item(
    ci_id: str,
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
        _read_ci_for_write(session, ci_id=ci_id, tenant_id=tenant_id)

        try:
            execute_sql(
                session,
                """
                DELETE FROM configuration_items
                WHERE id = %s AND tenant_id = %s
                """,
                (ci_id, tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message=(
                    "Configuration item cannot be deleted while referenced by other records."
                ),
            )


def archive_configuration_item(
    ci_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> ConfigurationItemPublic:
    return _set_configuration_item_archived_at(
        ci_id,
        archived=True,
        tenant_filter=tenant_filter,
        current_user=current_user,
    )


def restore_configuration_item(
    ci_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> ConfigurationItemPublic:
    return _set_configuration_item_archived_at(
        ci_id,
        archived=False,
        tenant_filter=tenant_filter,
        current_user=current_user,
    )


def _set_configuration_item_archived_at(
    ci_id: str,
    *,
    archived: bool,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> ConfigurationItemPublic:
    with get_session() as session:
        tenant_id = resolve_tenant_write_id_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
        _read_ci_for_write(session, ci_id=ci_id, tenant_id=tenant_id)
        archive_expression = "COALESCE(archived_at, now())" if archived else "NULL"
        row = fetch_one(
            session,
            f"""
            UPDATE configuration_items
            SET archived_at = {archive_expression},
                updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {CI_SELECT_COLUMNS}
            """,
            (ci_id, tenant_id),
        )
        session.commit()

        assert row is not None
        return configuration_item_from_row(row)


def list_relationships_for_configuration_item(
    ci_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[ConfigurationRelationshipPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        item_row = fetch_one(
            session,
            """
            SELECT id
            FROM configuration_items
            WHERE id = %s AND tenant_id = ANY(%s)
            """,
            (ci_id, tenant_scope_ids),
        )
        if not item_row:
            raise _ci_not_found()
        return [
            configuration_relationship_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {RELATIONSHIP_SELECT_COLUMNS}
                FROM configuration_item_relationships
                WHERE tenant_id = ANY(%s)
                  AND (source_ci_id = %s OR target_ci_id = %s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids, ci_id, ci_id),
            )
        ]


def create_configuration_relationship(
    ci_id: str,
    relationship: ConfigurationRelationshipCreate,
    *,
    current_user: UserPublic,
) -> ConfigurationRelationshipPublic:
    with get_session() as session:
        tenant_id = current_user.current_tenant_id
        _ensure_ci_exists_in_tenant(
            session,
            ci_id=ci_id,
            tenant_id=tenant_id,
            message="Configuration item does not exist.",
        )
        _ensure_ci_exists_in_tenant(
            session,
            ci_id=relationship.target_ci_id,
            tenant_id=tenant_id,
            message="Target configuration item does not exist.",
        )
        if ci_id == relationship.target_ci_id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="A configuration item cannot relate to itself.",
            )

        row = None
        try:
            row = fetch_one(
                session,
                f"""
                INSERT INTO configuration_item_relationships (
                    id, tenant_id, source_ci_id, target_ci_id, relationship_type
                )
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (tenant_id, source_ci_id, target_ci_id, relationship_type) DO UPDATE
                SET updated_at = configuration_item_relationships.updated_at
                RETURNING {RELATIONSHIP_SELECT_COLUMNS}
                """,
                (
                    generate_ulid(),
                    tenant_id,
                    ci_id,
                    relationship.target_ci_id,
                    relationship.relationship_type.strip(),
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Configuration item does not exist.",
                check_message="A configuration item cannot relate to itself.",
            )

        assert row is not None
        return configuration_relationship_from_row(row)


def delete_configuration_relationship(
    relationship_id: str,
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
            DELETE FROM configuration_item_relationships
            WHERE id = %s AND tenant_id = %s
            RETURNING id
            """,
            (relationship_id, tenant_id),
        )
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Relationship not found.",
            )
        session.commit()
