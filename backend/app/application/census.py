from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
)
from backend.app.domain.persons import (
    IdentityCreate,
    IdentityPublic,
    PersonCreate,
    PersonPublic,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import identity_from_row, person_from_row


def list_persons(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[PersonPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            person_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, current_identity_id
                FROM persons
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_person(
    person: PersonCreate,
    *,
    current_user: UserPublic,
) -> PersonPublic:
    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="identities",
            record_id=person.current_identity_id,
            tenant_id=current_user.tenant_id,
            missing_message="Current identity does not exist.",
        )

        created_person_row = None
        try:
            created_person_row = fetch_one(
                session,
                """
                INSERT INTO persons (id, tenant_id, current_identity_id)
                VALUES (%s, %s, %s)
                RETURNING id, tenant_id, current_identity_id
                """,
                (generate_ulid(), current_user.tenant_id, person.current_identity_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Current identity does not exist.",
            )

        assert created_person_row is not None
        return person_from_row(created_person_row)


def list_identities(
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[IdentityPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            identity_from_row(row)
            for row in fetch_all(
                session,
                """
                SELECT id, tenant_id, person_id, last_name, first_name, middle_name
                FROM identities
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_identity(
    identity: IdentityCreate,
    *,
    current_user: UserPublic,
) -> IdentityPublic:
    identity_id = generate_ulid()

    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=identity.person_id,
            tenant_id=current_user.tenant_id,
            missing_message="Person does not exist.",
        )

        created_identity_row = None
        try:
            created_identity_row = fetch_one(
                session,
                """
                INSERT INTO identities (id, tenant_id, person_id, last_name, first_name, middle_name)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, tenant_id, person_id, last_name, first_name, middle_name
                """,
                (
                    identity_id,
                    current_user.tenant_id,
                    identity.person_id,
                    identity.last_name.strip(),
                    identity.first_name.strip(),
                    identity.middle_name.strip() if identity.middle_name else None,
                ),
            )
            execute_sql(
                session,
                """
                UPDATE persons
                SET current_identity_id = %s, updated_at = now()
                WHERE id = %s AND tenant_id = %s AND current_identity_id IS NULL
                """,
                (identity_id, identity.person_id, current_user.tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(
                exc,
                foreign_key_message="Person does not exist.",
            )

        assert created_identity_row is not None
        return identity_from_row(created_identity_row)
