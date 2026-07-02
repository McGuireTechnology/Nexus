from fastapi import APIRouter

from backend.app.api.education.catalog import router as catalog_router
from backend.app.api.education.calendars import router as calendars_router
from backend.app.api.education.employment_assignments import (
    router as employment_assignments_router,
)
from backend.app.api.education.employments import router as employments_router
from backend.app.api.education.enrollments import router as enrollments_router
from backend.app.api.education.me import router as me_router
from backend.app.api.education.schools import router as schools_router
from backend.app.api.education.years import router as years_router


router = APIRouter()
router.include_router(schools_router)
router.include_router(years_router)
router.include_router(calendars_router)
router.include_router(enrollments_router)
router.include_router(employments_router)
router.include_router(employment_assignments_router)
router.include_router(catalog_router)
router.include_router(me_router)
