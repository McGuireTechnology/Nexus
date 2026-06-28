from fastapi import APIRouter

from backend.app.api.assets.assignments import router as assignments_router
from backend.app.api.assets.catalog import router as catalog_router
from backend.app.api.assets.circulations import router as circulations_router
from backend.app.api.assets.inventory import router as inventory_router
from backend.app.api.assets.repairs import router as repairs_router


router = APIRouter()
router.include_router(catalog_router)
router.include_router(inventory_router)
router.include_router(assignments_router)
router.include_router(circulations_router)
router.include_router(repairs_router)
