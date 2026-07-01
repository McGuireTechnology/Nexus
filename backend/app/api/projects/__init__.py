from fastapi import APIRouter

from backend.app.api.projects.issues import router as issues_router
from backend.app.api.projects.me import router as me_router
from backend.app.api.projects.projects import router as projects_router


router = APIRouter()
router.include_router(me_router)
router.include_router(projects_router)
router.include_router(issues_router)
