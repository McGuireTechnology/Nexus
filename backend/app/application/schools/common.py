from fastapi import HTTPException, status

from backend.app.application.tenancy import resolve_tenant_write_id_for_filter
from backend.app.domain.users import UserPublic
from backend.app.infrastructure.database import fetch_one


def education_not_found(resource: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"{resource} not found.",
    )


def read_education_record_for_write(
    session,
    *,
    table: str,
    record_id: str,
    tenant_id: str,
    select_columns: str,
    resource: str,
):
    row = fetch_one(
        session,
        f"""
        SELECT {select_columns}
        FROM {table}
        WHERE id = %s
        """,
        (record_id,),
    )
    if not row:
        raise education_not_found(resource)
    if str(row["tenant_id"]) != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Selected tenant filter does not match this {resource.lower()}.",
        )
    return row


def resolve_education_write_tenant(
    session,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> str:
    return resolve_tenant_write_id_for_filter(
        session,
        requested_scope=tenant_filter,
        current_user=current_user,
    )
