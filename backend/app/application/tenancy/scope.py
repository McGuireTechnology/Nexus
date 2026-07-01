from fastapi import HTTPException, Request, status
from sqlmodel import Session

from backend.app.core.config import ROOT_TENANT_ID
from backend.app.domain.users import UserPublic
from backend.app.application.tenancy.membership import resolve_accessible_tenant_ids


def resolve_tenant_scope_ids(
    session: Session,
    request: Request,
    current_user: UserPublic,
) -> list[str]:
    return resolve_tenant_scope_ids_for_filter(
        session,
        requested_scope=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


def resolve_tenant_scope_ids_for_filter(
    session: Session,
    *,
    requested_scope: str | None,
    current_user: UserPublic,
) -> list[str]:
    accessible_tenant_ids = resolve_accessible_tenant_ids(session, current_user)

    if not accessible_tenant_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tenant access is configured for this user.",
        )

    requested_scope = (requested_scope or "").strip()

    if not requested_scope:
        if current_user.current_tenant_id in accessible_tenant_ids:
            return [current_user.current_tenant_id]

        return [accessible_tenant_ids[0]]

    if requested_scope.lower() == "all":
        if len(accessible_tenant_ids) < 2:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="All-tenant scope requires access to multiple tenants.",
            )

        return accessible_tenant_ids

    if requested_scope not in accessible_tenant_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Requested tenant filter is not allowed.",
        )

    return [requested_scope]


def resolve_object_tenant_scope_ids(
    session: Session,
    request: Request,
    current_user: UserPublic,
) -> list[str]:
    return resolve_object_tenant_scope_ids_for_filter(
        session,
        requested_scope=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


def resolve_object_tenant_scope_ids_for_filter(
    session: Session,
    *,
    requested_scope: str | None,
    current_user: UserPublic,
) -> list[str]:
    tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
        session,
        requested_scope=requested_scope,
        current_user=current_user,
    )

    if ROOT_TENANT_ID not in tenant_scope_ids:
        return [*tenant_scope_ids, ROOT_TENANT_ID]

    return tenant_scope_ids


def resolve_tenant_write_id(
    session: Session,
    request: Request,
    current_user: UserPublic,
) -> str:
    return resolve_tenant_write_id_for_filter(
        session,
        requested_scope=request.headers.get("X-Tenant-Filter", ""),
        current_user=current_user,
    )


def resolve_tenant_write_id_for_filter(
    session: Session,
    *,
    requested_scope: str | None,
    current_user: UserPublic,
) -> str:
    tenant_scope_ids = resolve_tenant_scope_ids_for_filter(
        session,
        requested_scope=requested_scope,
        current_user=current_user,
    )

    if len(tenant_scope_ids) != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Select a specific tenant filter before creating records.",
        )

    return tenant_scope_ids[0]