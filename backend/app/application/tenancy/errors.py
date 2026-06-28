import re

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError


def integrity_error_type(exc: IntegrityError) -> str:
    original_error = getattr(exc, "orig", None)
    return type(original_error).__name__ if original_error else ""


def raise_integrity_http_error(
    exc: IntegrityError,
    *,
    unique_message: str | None = None,
    foreign_key_message: str | None = None,
    check_message: str | None = None,
):
    error_type = integrity_error_type(exc)

    if error_type == "UniqueViolation" and unique_message:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=unique_message,
        ) from exc

    if error_type == "ForeignKeyViolation" and foreign_key_message:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=foreign_key_message,
        ) from exc

    if error_type == "CheckViolation" and check_message:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=check_message,
        ) from exc

    raise exc


def normalize_email(email: str) -> str:
    normalized = email.strip().lower()

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", normalized):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Enter a valid email address.",
        )

    return normalized