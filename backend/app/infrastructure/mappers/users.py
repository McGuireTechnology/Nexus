from collections.abc import Mapping
from typing import Any

from backend.app.domain.users import UserGroupMembershipPublic, UserGroupPublic, UserPublic


def user_from_row(row: Mapping[str, Any]) -> UserPublic:
    return UserPublic(
        id=str(row["id"]),
        username=row["username"],
        email=row["email"],
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]) if row["person_id"] else None,
        created_at=row["created_at"],
    )


def user_group_from_row(row: Mapping[str, Any]) -> UserGroupPublic:
    return UserGroupPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def user_group_membership_from_row(row: Mapping[str, Any]) -> UserGroupMembershipPublic:
    return UserGroupMembershipPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        user_id=str(row["user_id"]),
        user_group_id=str(row["user_group_id"]),
        created_at=row["created_at"],
    )