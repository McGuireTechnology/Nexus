from collections.abc import Mapping
from typing import Any

from backend.app.domain.configuration import (
    ConfigurationItemPublic,
    ConfigurationRelationshipPublic,
)


def configuration_item_from_row(row: Mapping[str, Any]) -> ConfigurationItemPublic:
    return ConfigurationItemPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        ci_type=row["ci_type"],
        description=row["description"],
        archived_at=row["archived_at"],
        created_at=row["created_at"],
    )


def configuration_relationship_from_row(
    row: Mapping[str, Any],
) -> ConfigurationRelationshipPublic:
    return ConfigurationRelationshipPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        source_ci_id=str(row["source_ci_id"]),
        target_ci_id=str(row["target_ci_id"]),
        relationship_type=row["relationship_type"],
        created_at=row["created_at"],
    )
