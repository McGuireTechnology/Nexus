from collections.abc import Mapping
from typing import Any

from backend.app.domain.tenants import TenantPublic


def tenant_from_row(row: Mapping[str, Any]) -> TenantPublic:
    return TenantPublic(
        id=str(row["id"]),
        name=row["name"],
        key=row["key"],
        tenant_admin_group_id=str(row["tenant_admin_group_id"]),
        tenant_users_group_id=str(row["tenant_users_group_id"]),
        archived_at=row["archived_at"],
        created_at=row["created_at"],
    )
