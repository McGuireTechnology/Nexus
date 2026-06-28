from fastapi import HTTPException, status
from sqlmodel import Session

from backend.app.core.config import ROOT_TENANT_ID
from backend.app.infrastructure.database import fetch_one


def ensure_tenant_record_exists(
    session: Session,
    *,
    table: str,
    record_id: str | None,
    tenant_id: str,
    missing_message: str,
    include_root_shared: bool = False,
) -> None:
    if not record_id:
        return

    if include_root_shared:
        row = fetch_one(
            session,
            f"SELECT id FROM {table} WHERE id = %s AND tenant_id = ANY(%s)",
            (record_id, [tenant_id, ROOT_TENANT_ID]),
        )
    else:
        row = fetch_one(
            session,
            f"SELECT id FROM {table} WHERE id = %s AND tenant_id = %s",
            (record_id, tenant_id),
        )

    if not row:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=missing_message,
        )