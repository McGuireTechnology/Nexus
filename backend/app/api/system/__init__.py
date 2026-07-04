from fastapi import APIRouter

from backend.app.api.system.groups import router as groups_router
from backend.app.api.system.health import router as health_router
from backend.app.api.system.me import router as me_router
from backend.app.api.system.tenant_me import router as tenant_me_router
from backend.app.api.system.tenants import router as tenants_router
from backend.app.api.system.users import router as users_router


router = APIRouter()
router.include_router(health_router)
router.include_router(me_router)
router.include_router(tenant_me_router)
router.include_router(tenants_router)
router.include_router(users_router)
router.include_router(groups_router)
