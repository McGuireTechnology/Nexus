from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_default_groups,
    ensure_user_membership,
    raise_integrity_http_error,
    resolve_tenant_scope_ids_for_filter,
)
from backend.app.domain.tenants import TenantCreate, TenantPublic
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import tenant_from_row


def list_tenants(*, tenant_filter: str | None, current_user: UserPublic) -> list[TenantPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            tenant_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, name, tenant_admin_group_id, tenant_users_group_id, created_at
                FROM tenants
                WHERE id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_tenant(tenant: TenantCreate, *, current_user: UserPublic) -> TenantPublic:
    with get_session() as session:
        created_tenant_row = None
        try:
            created_tenant_row = fetch_one(
                session,
                """
                INSERT INTO tenants (id, name)
                VALUES (%s, %s)
                RETURNING id, name, created_at
                """,
                (generate_ulid(), tenant.name.strip()),
            )

            tenant_admin_group_id, tenant_users_group_id = ensure_tenant_default_groups(
                session,
                str(created_tenant_row["id"]),
            )

            execute_sql(
                session,
                """
                UPDATE users
                SET tenant_id = %s, updated_at = now()
                WHERE id = %s
                """,
                (created_tenant_row["id"], current_user.id),
            )

            ensure_user_membership(
                session,
                tenant_id=str(created_tenant_row["id"]),
                user_id=current_user.id,
                user_group_id=tenant_admin_group_id,
            )
            ensure_user_membership(
                session,
                tenant_id=str(created_tenant_row["id"]),
                user_id=current_user.id,
                user_group_id=tenant_users_group_id,
            )

            created_tenant_row = fetch_one(
                session,
                """
                SELECT id, name, tenant_admin_group_id, tenant_users_group_id, created_at
                FROM tenants
                WHERE id = %s
                """,
                (created_tenant_row["id"],),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                unique_message="A tenant with that name already exists.",
            )

        assert created_tenant_row is not None
        return tenant_from_row(created_tenant_row)
