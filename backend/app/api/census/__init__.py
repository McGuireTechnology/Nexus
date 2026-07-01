from fastapi import APIRouter

from backend.app.api.census.contacts import router as contacts_router
from backend.app.api.census.identities import router as identities_router
from backend.app.api.census.persons import router as persons_router


router = APIRouter()
router.include_router(persons_router)
router.include_router(identities_router)
router.include_router(contacts_router)
