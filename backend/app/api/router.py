from fastapi import APIRouter

from backend.app.api.auth import router as auth_router
from backend.app.api.assets import router as assets_router
from backend.app.api.census import router as census_router
from backend.app.api.locations import router as locations_router
from backend.app.api.schools import router as schools_router
from backend.app.api.system import router as system_router
from backend.app.api.tenants import router as tenants_router
from backend.app.api.users import router as users_router


router = APIRouter()
router.include_router(system_router)
router.include_router(auth_router)
router.include_router(tenants_router)
router.include_router(users_router)
router.include_router(assets_router)
router.include_router(census_router)
router.include_router(locations_router)
router.include_router(schools_router)
