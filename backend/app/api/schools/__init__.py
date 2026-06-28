from fastapi import APIRouter

from backend.app.api.schools.calendars import router as calendars_router
from backend.app.api.schools.employment_assignments import router as employment_assignments_router
from backend.app.api.schools.employments import router as employments_router
from backend.app.api.schools.enrollments import router as enrollments_router
from backend.app.api.schools.schools import router as schools_router
from backend.app.api.schools.years import router as years_router


router = APIRouter()
router.include_router(schools_router)
router.include_router(years_router)
router.include_router(calendars_router)
router.include_router(enrollments_router)
router.include_router(employments_router)
router.include_router(employment_assignments_router)


__all__ = ["router"]