from collections.abc import Mapping
from typing import Any

from backend.app.domain.users import CurrentUser, GroupPublic, UserPublic


def user_from_row(row: Mapping[str, Any]) -> UserPublic:
    return UserPublic(
        id=str(row["id"]),
        username=row["username"],
        email=row["email"],
        person_id=str(row["person_id"]) if row["person_id"] else None,
        deactivated_at=row.get("deactivated_at"),
        created_at=row["created_at"],
    )


def current_user_from_row(row: Mapping[str, Any]) -> CurrentUser:
    return CurrentUser(
        id=str(row["id"]),
        username=row["username"],
        email=row["email"],
        current_tenant_id=str(row["current_tenant_id"]),
        current_project_id=str(row["current_project_id"]) if row.get("current_project_id") else None,
        current_school_id=str(row["current_school_id"]) if row.get("current_school_id") else None,
        current_school_year_id=str(row["current_school_year_id"]) if row.get("current_school_year_id") else None,
        current_school_calendar_id=(
            str(row["current_school_calendar_id"]) if row.get("current_school_calendar_id") else None
        ),
        person_id=str(row["person_id"]) if row["person_id"] else None,
        deactivated_at=row.get("deactivated_at"),
        created_at=row["created_at"],
    )


def group_from_row(row: Mapping[str, Any]) -> GroupPublic:
    return GroupPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        project_id=str(row["project_id"]) if row.get("project_id") else None,
        name=row["name"],
        archived_at=row.get("archived_at"),
        created_at=row["created_at"],
    )
