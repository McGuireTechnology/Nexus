from fastapi import APIRouter

from backend.app.api.tenants.me import router as me_router
from backend.app.api.tenants.tenants import router as tenants_router


router = APIRouter()
router.include_router(me_router)
router.include_router(tenants_router)
