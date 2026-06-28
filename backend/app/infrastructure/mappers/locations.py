from collections.abc import Mapping
from typing import Any

from backend.app.domain.locations import LocationPublic, LocationTypePublic


def location_type_from_row(row: Mapping[str, Any]) -> LocationTypePublic:
    return LocationTypePublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def location_from_row(row: Mapping[str, Any]) -> LocationPublic:
    return LocationPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        parent_id=str(row["parent_id"]) if row["parent_id"] else None,
        name=row["name"],
        type_id=str(row["type_id"]),
        created_at=row["created_at"],
    )