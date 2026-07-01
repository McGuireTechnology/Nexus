from fastapi import APIRouter

from backend.app.api.users.groups import router as groups_router
from backend.app.api.users.me import router as me_router
from backend.app.api.users.users import router as users_router


router = APIRouter()
router.include_router(me_router)
router.include_router(users_router)
router.include_router(groups_router)
