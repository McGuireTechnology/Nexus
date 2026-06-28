from collections.abc import Mapping
from typing import Any

from backend.app.domain.persons import IdentityPublic, PersonPublic


def person_from_row(row: Mapping[str, Any]) -> PersonPublic:
    return PersonPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        current_identity_id=str(row["current_identity_id"]) if row["current_identity_id"] else None,
    )


def identity_from_row(row: Mapping[str, Any]) -> IdentityPublic:
    return IdentityPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]),
        last_name=row["last_name"],
        first_name=row["first_name"],
        middle_name=row["middle_name"],
    )