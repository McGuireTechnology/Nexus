from fastapi import APIRouter

from backend.app.api.assets.assignments import router as assignments_router
from backend.app.api.assets.assets import router as assets_router
from backend.app.api.assets.circulations import router as circulations_router
from backend.app.api.assets.manufacturers import router as manufacturers_router
from backend.app.api.assets.models import router as models_router
from backend.app.api.assets.repairs import router as repairs_router
from backend.app.api.assets.types import router as types_router


router = APIRouter()
router.include_router(manufacturers_router)
router.include_router(types_router)
router.include_router(models_router)
router.include_router(assets_router)
router.include_router(assignments_router)
router.include_router(circulations_router)
router.include_router(repairs_router)
