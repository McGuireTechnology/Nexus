"""add shared workspaces

Revision ID: 20260628_0027
Revises: 20260628_0026
Create Date: 2026-06-28 00:27:00.000000

"""
from typing import Sequence, Union

from alembic import op
from sqlalchemy import text

from backend.app.ids import generate_ulid

revision: str = "20260628_0027"
down_revision: Union[str, None] = "20260628_0026"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

DEFAULT_WORKSPACE_NAME = "Shared Workspace"
DEFAULT_WORKSPACE_DESCRIPTION = "All objects for this tenant are available here."


def upgrade() -> None:
    connection = op.get_bind()
    connection.execute(
        text(
            """
            ALTER TABLE workspaces
            ADD COLUMN IF NOT EXISTS is_default BOOLEAN NOT NULL DEFAULT FALSE
            """
        )
    )
    connection.execute(
        text(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS workspaces_tenant_default_key
            ON workspaces(tenant_id)
            WHERE is_default
            """
        )
    )

    tenant_rows = connection.execute(
        text(
            """
            SELECT t.id,
                   existing_default.id AS default_workspace_id,
                   named_default.id AS named_workspace_id
            FROM tenants t
            LEFT JOIN workspaces existing_default
                ON existing_default.tenant_id = t.id
               AND existing_default.is_default = TRUE
            LEFT JOIN LATERAL (
                SELECT w.id
                FROM workspaces w
                WHERE w.tenant_id = t.id
                  AND w.name = :workspace_name
                ORDER BY w.created_at ASC
                LIMIT 1
            ) named_default ON TRUE
            ORDER BY t.created_at ASC
            """
        ),
        {"workspace_name": DEFAULT_WORKSPACE_NAME},
    ).fetchall()

    for tenant_row in tenant_rows:
        if tenant_row.default_workspace_id:
            continue

        if tenant_row.named_workspace_id:
            connection.execute(
                text(
                    """
                    UPDATE workspaces
                    SET is_default = TRUE,
                        updated_at = now()
                    WHERE id = :workspace_id
                    """
                ),
                {"workspace_id": tenant_row.named_workspace_id},
            )
            continue

        connection.execute(
            text(
                """
                INSERT INTO workspaces (id, tenant_id, name, description, is_default)
                VALUES (:id, :tenant_id, :name, :description, TRUE)
                """
            ),
            {
                "id": generate_ulid(),
                "tenant_id": tenant_row.id,
                "name": DEFAULT_WORKSPACE_NAME,
                "description": DEFAULT_WORKSPACE_DESCRIPTION,
            },
        )


def downgrade() -> None:
    connection = op.get_bind()
    connection.execute(text("DROP INDEX IF EXISTS workspaces_tenant_default_key"))
    connection.execute(text("ALTER TABLE workspaces DROP COLUMN IF EXISTS is_default"))