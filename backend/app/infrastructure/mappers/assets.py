from collections.abc import Mapping
from typing import Any

from backend.app.domain.assets import (
    AssetAssignmentPublic,
    AssetCirculationPublic,
    AssetManufacturerPublic,
    AssetModelPublic,
    AssetPublic,
    AssetRepairPublic,
    AssetTypePublic,
)


def asset_manufacturer_from_row(row: Mapping[str, Any]) -> AssetManufacturerPublic:
    return AssetManufacturerPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


def asset_type_from_row(row: Mapping[str, Any]) -> AssetTypePublic:
    return AssetTypePublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        end_of_support_label=row["end_of_support_label"],
        created_at=row["created_at"],
    )


def asset_model_from_row(row: Mapping[str, Any]) -> AssetModelPublic:
    return AssetModelPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        name=row["name"],
        tracking_type=row["tracking_type"],
        asset_type_id=str(row["asset_type_id"]),
        manufacturer_id=str(row["manufacturer_id"]),
        end_of_support=row["end_of_support"],
        created_at=row["created_at"],
    )


def asset_from_row(row: Mapping[str, Any]) -> AssetPublic:
    return AssetPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        model_id=str(row["model_id"]),
        project_id=str(row["project_id"]) if row["project_id"] else None,
        name=row["name"],
        serial_number=row["serial_number"],
        quantity=row["quantity"],
        status=row["status"],
        archived_at=row["archived_at"],
        retired_at=row["retired_at"],
        disposed_at=row["disposed_at"],
        lost_at=row["lost_at"],
        stolen_at=row["stolen_at"],
        created_at=row["created_at"],
    )


def asset_assignment_from_row(row: Mapping[str, Any]) -> AssetAssignmentPublic:
    return AssetAssignmentPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        asset_id=str(row["asset_id"]),
        person_id=str(row["person_id"]) if row["person_id"] else None,
        location_id=str(row["location_id"]) if row["location_id"] else None,
        start_date=row["start_date"],
        end_date=row["end_date"],
        created_at=row["created_at"],
    )


def asset_circulation_from_row(row: Mapping[str, Any]) -> AssetCirculationPublic:
    return AssetCirculationPublic(
        id=str(row["id"]),
        tenant_id=str(row["tenant_id"]),
        asset_id=str(row["asset_id"]),
        circulation_type=row["circulation_type"],
        person_id=str(row["person_id"]) if row["person_id"] else None,
        location_id=str(row["location_id"]) if row["location_id"] else None,
        occurred_at=row["occurred_at"],
        notes=row["notes"],
        created_at=row["created_at"],
    )


def asset_repair_from_row(row: Mapping[str, Any]) -> AssetRepairPublic:
    return AssetRepairPublic(
        id=str(row["id"]),
        issue_id=str(row["issue_id"]),
        tenant_id=str(row["tenant_id"]),
        asset_id=str(row["asset_id"]),
        title=row["title"],
        description=row["description"],
        location_id=str(row["location_id"]) if row["location_id"] else None,
        status=row["status"],
        priority=row["priority"],
        reported_at=row["reported_at"],
        resolved_at=row["resolved_at"],
        created_at=row["created_at"],
    )
