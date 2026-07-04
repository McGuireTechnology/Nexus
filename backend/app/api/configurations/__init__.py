from fastapi import APIRouter

from backend.app.api.configurations.configuration_items import (
    router as configuration_items_router,
)
from backend.app.api.configurations.relationships import router as relationships_router


router = APIRouter()
router.include_router(configuration_items_router)
router.include_router(relationships_router)
