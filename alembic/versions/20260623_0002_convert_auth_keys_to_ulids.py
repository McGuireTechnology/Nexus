"""convert auth keys to ulids

Revision ID: 20260623_0002
Revises: 20260623_0001
Create Date: 2026-06-23 00:00:01.000000

"""
import secrets
import time
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy import text

revision: str = "20260623_0002"
down_revision: Union[str, None] = "20260623_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ULID_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def generate_ulid() -> str:
    value = (int(time.time() * 1000) << 80) | secrets.randbits(80)
    chars = []

    for _ in range(26):
        chars.append(ULID_ALPHABET[value & 0b11111])
        value >>= 5

    return "".join(reversed(chars))


def column_type(table_name: str, column_name: str) -> str | None:
    connection = op.get_bind()
    return connection.execute(
        text(
            """
            SELECT udt_name
            FROM information_schema.columns
            WHERE table_schema = 'public'
              AND table_name = :table_name
              AND column_name = :column_name
            """
        ),
        {"table_name": table_name, "column_name": column_name},
    ).scalar()


def upgrade() -> None:
    if column_type("users", "id") != "uuid":
        return

    connection = op.get_bind()
    users = connection.execute(text("SELECT id::text FROM users")).scalars().all()
    user_ids = {user_id: generate_ulid() for user_id in users}

    op.execute("ALTER TABLE revoked_tokens DROP CONSTRAINT IF EXISTS revoked_tokens_user_id_fkey")
    op.execute("ALTER TABLE revoked_tokens DROP CONSTRAINT IF EXISTS revoked_tokens_pkey")
    op.execute("ALTER TABLE users DROP CONSTRAINT IF EXISTS users_pkey")

    op.add_column("users", sa.Column("id_ulid", sa.CHAR(length=26), nullable=True))
    for old_id, new_id in user_ids.items():
        connection.execute(
            text("UPDATE users SET id_ulid = :new_id WHERE id::text = :old_id"),
            {"new_id": new_id, "old_id": old_id},
        )
    op.alter_column("users", "id_ulid", nullable=False)

    op.add_column("revoked_tokens", sa.Column("jti_ulid", sa.CHAR(length=26), nullable=True))
    op.add_column("revoked_tokens", sa.Column("user_id_ulid", sa.CHAR(length=26), nullable=True))

    revoked_tokens = connection.execute(
        text("SELECT jti::text, user_id::text FROM revoked_tokens")
    ).all()
    for old_jti, old_user_id in revoked_tokens:
        connection.execute(
            text(
                """
                UPDATE revoked_tokens
                SET jti_ulid = :new_jti,
                    user_id_ulid = :new_user_id
                WHERE jti::text = :old_jti
                """
            ),
            {
                "new_jti": generate_ulid(),
                "new_user_id": user_ids[old_user_id],
                "old_jti": old_jti,
            },
        )

    op.alter_column("revoked_tokens", "jti_ulid", nullable=False)
    op.alter_column("revoked_tokens", "user_id_ulid", nullable=False)

    op.drop_column("revoked_tokens", "jti")
    op.drop_column("revoked_tokens", "user_id")
    op.drop_column("users", "id")

    op.alter_column("users", "id_ulid", new_column_name="id")
    op.alter_column("revoked_tokens", "jti_ulid", new_column_name="jti")
    op.alter_column("revoked_tokens", "user_id_ulid", new_column_name="user_id")

    op.create_primary_key("users_pkey", "users", ["id"])
    op.create_primary_key("revoked_tokens_pkey", "revoked_tokens", ["jti"])
    op.create_foreign_key(
        "revoked_tokens_user_id_fkey",
        "revoked_tokens",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    raise NotImplementedError("Cannot safely convert ULID keys back to UUID keys.")
