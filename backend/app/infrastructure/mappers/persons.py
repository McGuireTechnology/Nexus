from collections.abc import Mapping
from typing import Any

from backend.app.domain.persons import ContactPublic, IdentityPublic, PersonPublic


def person_from_row(row: Mapping[str, Any]) -> PersonPublic:
    return PersonPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        current_identity_id=str(row["current_identity_id"]) if row["current_identity_id"] else None,
        archived_at=row.get("archived_at"),
        created_at=row["created_at"],
    )


def identity_from_row(row: Mapping[str, Any]) -> IdentityPublic:
    return IdentityPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]),
        last_name=row["last_name"],
        first_name=row["first_name"],
        middle_name=row["middle_name"],
        deactivated_at=row.get("deactivated_at"),
        archived_at=row.get("archived_at"),
        created_at=row["created_at"],
    )


def contact_from_row(row: Mapping[str, Any]) -> ContactPublic:
    return ContactPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]),
        identity_id=str(row["identity_id"]) if row["identity_id"] else None,
        contact_type=row["contact_type"],
        value=row["value"],
        label=row["label"],
        sort_order=row["sort_order"],
        created_at=row["created_at"],
    )
