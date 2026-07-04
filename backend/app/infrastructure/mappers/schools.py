from collections.abc import Mapping
from typing import Any

from backend.app.domain.schools import (
    EmploymentAssignmentTypePublic,
    SchoolCalendarPublic,
    SchoolEmploymentAssignmentPublic,
    SchoolEmploymentPublic,
    SchoolEnrollmentPublic,
    SchoolGradeLevelPublic,
    SchoolPublic,
    SchoolYearPublic,
)


def school_from_row(row: Mapping[str, Any]) -> SchoolPublic:
    return SchoolPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        key=row["key"],
        archived_at=row["archived_at"],
        created_at=row["created_at"],
    )


def school_year_from_row(row: Mapping[str, Any]) -> SchoolYearPublic:
    return SchoolYearPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        key=row["key"],
        start=row["start_date"],
        end=row["end_date"],
        archived_at=row["archived_at"],
        is_current=row["is_current"],
        created_at=row["created_at"],
    )


def school_calendar_from_row(row: Mapping[str, Any]) -> SchoolCalendarPublic:
    return SchoolCalendarPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        school_id=str(row["school_id"]),
        calendar_id=str(row["calendar_id"]),
        name=row["name"],
        key=row["key"],
        created_at=row["created_at"],
    )


def school_enrollment_from_row(row: Mapping[str, Any]) -> SchoolEnrollmentPublic:
    return SchoolEnrollmentPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]),
        calendar_id=str(row["calendar_id"]),
        status=row["status"],
        withdrawn_at=row["withdrawn_at"],
        graduated_at=row["graduated_at"],
        transferred_at=row["transferred_at"],
        created_at=row["created_at"],
    )


def school_employment_from_row(row: Mapping[str, Any]) -> SchoolEmploymentPublic:
    return SchoolEmploymentPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]),
        start_date=row["start_date"],
        end_date=row["end_date"],
        status=row["status"],
        created_at=row["created_at"],
    )


def school_employment_assignment_from_row(
    row: Mapping[str, Any],
) -> SchoolEmploymentAssignmentPublic:
    return SchoolEmploymentAssignmentPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        person_id=str(row["person_id"]),
        school_id=str(row["school_id"]),
        start_date=row["start_date"],
        end_date=row["end_date"],
        status=row["status"],
        created_at=row["created_at"],
    )


def school_grade_level_from_row(row: Mapping[str, Any]) -> SchoolGradeLevelPublic:
    return SchoolGradeLevelPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        sort_order=row["sort_order"],
        created_at=row["created_at"],
    )


def employment_assignment_type_from_row(row: Mapping[str, Any]) -> EmploymentAssignmentTypePublic:
    return EmploymentAssignmentTypePublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        created_at=row["created_at"],
    )
