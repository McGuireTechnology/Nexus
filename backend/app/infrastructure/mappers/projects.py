from collections.abc import Mapping
from typing import Any

from backend.app.domain.projects import ProjectPublic


def project_from_row(row: Mapping[str, Any]) -> ProjectPublic:
    return ProjectPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        key=row["key"],
        description=row["description"],
        archived_at=row.get("archived_at"),
        created_at=row["created_at"],
    )
