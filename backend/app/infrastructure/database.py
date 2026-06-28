from contextlib import contextmanager
from functools import lru_cache
from typing import Any

from fastapi import HTTPException, status
from sqlmodel import Session, create_engine

from backend.app.core.config import DATABASE_URL


def require_database_url() -> str:
    if not DATABASE_URL:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not configured.",
        )

    return DATABASE_URL


@lru_cache(maxsize=1)
def get_engine():
    database_url = require_database_url()
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    return create_engine(database_url, pool_pre_ping=True)


@contextmanager
def get_session():
    with Session(get_engine()) as session:
        yield session


def fetch_one(session: Session, statement: str, params: tuple = ()) -> Any:
    return session.connection().exec_driver_sql(statement, params).mappings().first()


def fetch_all(session: Session, statement: str, params: tuple = ()) -> Any:
    return session.connection().exec_driver_sql(statement, params).mappings().all()


def execute_sql(session: Session, statement: str, params: tuple = ()):
    return session.connection().exec_driver_sql(statement, params)
