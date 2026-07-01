"""expand persons identities contacts

Revision ID: 20260628_0040
Revises: 20260628_0039
Create Date: 2026-06-28 00:40:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "20260628_0040"
down_revision: Union[str, None] = "20260628_0039"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE persons ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ")
    op.execute("CREATE INDEX IF NOT EXISTS persons_archived_at_idx ON persons(archived_at)")

    op.execute("ALTER TABLE identities ADD COLUMN IF NOT EXISTS deactivated_at TIMESTAMPTZ")
    op.execute("ALTER TABLE identities ADD COLUMN IF NOT EXISTS archived_at TIMESTAMPTZ")
    op.execute("CREATE INDEX IF NOT EXISTS identities_deactivated_at_idx ON identities(deactivated_at)")
    op.execute("CREATE INDEX IF NOT EXISTS identities_archived_at_idx ON identities(archived_at)")

    op.execute(
        """
        CREATE TABLE IF NOT EXISTS contacts (
            id CHAR(26) PRIMARY KEY,
            tenant_id CHAR(26) NOT NULL REFERENCES tenants(id) ON DELETE RESTRICT,
            person_id CHAR(26) NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
            identity_id CHAR(26) REFERENCES identities(id) ON DELETE CASCADE,
            contact_type VARCHAR(80) NOT NULL,
            value VARCHAR(255) NOT NULL,
            label VARCHAR(120),
            sort_order INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            CHECK (char_length(contact_type) > 0),
            CHECK (char_length(value) > 0)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS contacts_tenant_id_idx ON contacts(tenant_id)")
    op.execute("CREATE INDEX IF NOT EXISTS contacts_person_id_idx ON contacts(person_id)")
    op.execute("CREATE INDEX IF NOT EXISTS contacts_identity_id_idx ON contacts(identity_id)")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS contacts_identity_id_idx")
    op.execute("DROP INDEX IF EXISTS contacts_person_id_idx")
    op.execute("DROP INDEX IF EXISTS contacts_tenant_id_idx")
    op.execute("DROP TABLE IF EXISTS contacts")

    op.execute("DROP INDEX IF EXISTS identities_archived_at_idx")
    op.execute("DROP INDEX IF EXISTS identities_deactivated_at_idx")
    op.execute("ALTER TABLE identities DROP COLUMN IF EXISTS archived_at")
    op.execute("ALTER TABLE identities DROP COLUMN IF EXISTS deactivated_at")

    op.execute("DROP INDEX IF EXISTS persons_archived_at_idx")
    op.execute("ALTER TABLE persons DROP COLUMN IF EXISTS archived_at")
