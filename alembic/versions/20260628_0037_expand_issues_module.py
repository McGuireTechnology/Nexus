"""expand issues module

Revision ID: 20260628_0037
Revises: 20260628_0036
Create Date: 2026-06-28 00:37:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0037"
down_revision: Union[str, None] = "20260628_0036"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _catalog_table(name: str) -> None:
    op.execute(
        f"""
        CREATE TABLE IF NOT EXISTS {name} (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            name VARCHAR(120) NOT NULL,
            description TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (tenant_id, name)
        )
        """
    )
    op.execute(f"CREATE INDEX IF NOT EXISTS {name}_tenant_id_idx ON {name}(tenant_id)")


def upgrade() -> None:
    op.execute("ALTER TABLE issues DROP CONSTRAINT IF EXISTS issues_issue_type_check")
    op.execute("ALTER TABLE issues DROP CONSTRAINT IF EXISTS service_requests_request_type_check")
    op.execute("ALTER TABLE issues DROP CONSTRAINT IF EXISTS service_requests_status_check")
    op.execute("ALTER TABLE issues DROP CONSTRAINT IF EXISTS service_requests_priority_check")
    op.execute("ALTER TABLE issues ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ")
    op.execute("CREATE INDEX IF NOT EXISTS issues_archived_at_idx ON issues(archived_at)")

    for table_name in (
        "issue_types",
        "issue_statuses",
        "issue_priorities",
        "issue_workflows",
        "issue_link_types",
        "issue_fields",
        "issue_screens",
    ):
        _catalog_table(table_name)

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS issue_workflow_statuses (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            workflow_id CHAR(26) NOT NULL REFERENCES issue_workflows(id) ON DELETE CASCADE,
            status_id CHAR(26) NOT NULL REFERENCES issue_statuses(id) ON DELETE CASCADE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (tenant_id, workflow_id, status_id)
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS issue_workflow_statuses_tenant_id_idx ON issue_workflow_statuses(tenant_id)"
    )

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS issue_workflow_transitions (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            workflow_id CHAR(26) NOT NULL REFERENCES issue_workflows(id) ON DELETE CASCADE,
            from_status_id CHAR(26) REFERENCES issue_statuses(id) ON DELETE CASCADE,
            to_status_id CHAR(26) NOT NULL REFERENCES issue_statuses(id) ON DELETE CASCADE,
            name VARCHAR(120) NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (tenant_id, workflow_id, from_status_id, to_status_id, name)
        )
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS issue_workflow_transitions_tenant_id_idx ON issue_workflow_transitions(tenant_id)"
    )

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS issue_screen_fields (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            screen_id CHAR(26) NOT NULL REFERENCES issue_screens(id) ON DELETE CASCADE,
            field_id CHAR(26) NOT NULL REFERENCES issue_fields(id) ON DELETE CASCADE,
            sort_order INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (tenant_id, screen_id, field_id)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS issue_screen_fields_tenant_id_idx ON issue_screen_fields(tenant_id)")

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS issue_comments (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            issue_id CHAR(26) NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
            user_id CHAR(26) REFERENCES users(id) ON DELETE SET NULL,
            body TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS issue_comments_issue_id_idx ON issue_comments(issue_id)")

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS issue_attachments (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            issue_id CHAR(26) NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
            file_name VARCHAR(255) NOT NULL,
            url TEXT,
            content_type VARCHAR(120),
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS issue_attachments_issue_id_idx ON issue_attachments(issue_id)")

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS issue_links (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            issue_id CHAR(26) NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
            linked_issue_id CHAR(26) NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
            link_type_id CHAR(26) REFERENCES issue_link_types(id) ON DELETE SET NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (issue_id <> linked_issue_id),
            UNIQUE (tenant_id, issue_id, linked_issue_id, link_type_id)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS issue_links_issue_id_idx ON issue_links(issue_id)")

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS issue_history (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            issue_id CHAR(26) NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
            event_type VARCHAR(80) NOT NULL,
            details TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS issue_history_issue_id_idx ON issue_history(issue_id)")

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS issue_watchers (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            issue_id CHAR(26) NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
            user_id CHAR(26) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            UNIQUE (tenant_id, issue_id, user_id)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS issue_watchers_issue_id_idx ON issue_watchers(issue_id)")


def downgrade() -> None:
    for table_name in (
        "issue_watchers",
        "issue_history",
        "issue_links",
        "issue_attachments",
        "issue_comments",
        "issue_screen_fields",
        "issue_workflow_transitions",
        "issue_workflow_statuses",
        "issue_screens",
        "issue_fields",
        "issue_link_types",
        "issue_workflows",
        "issue_priorities",
        "issue_statuses",
        "issue_types",
    ):
        op.execute(f"DROP TABLE IF EXISTS {table_name}")

    op.execute("DROP INDEX IF EXISTS issues_archived_at_idx")
    op.execute("ALTER TABLE issues DROP COLUMN IF EXISTS archived_at")
