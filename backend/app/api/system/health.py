from fastapi import APIRouter

from backend.app.core.config import APP_VERSION, DATABASE_URL
from backend.app.domain.system import HealthResponse
from backend.app.infrastructure.database import execute_sql, get_session


router = APIRouter(tags=["System: Health"])


@router.get("/")
def read_root():
    return {"message": "Hello from Nexus API", "version": APP_VERSION}


@router.get("/health", response_model=HealthResponse)
def health_check():
    if not DATABASE_URL:
        return {"status": "ok", "database": "not configured", "version": APP_VERSION}

    with get_session() as session:
        execute_sql(session, "SELECT 1")

    return {"status": "ok", "database": "ok", "version": APP_VERSION}
