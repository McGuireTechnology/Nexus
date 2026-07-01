from fastapi import APIRouter

from backend.app.api.system.health import router as health_router


router = APIRouter()
router.include_router(health_router)
