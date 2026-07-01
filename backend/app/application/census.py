from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.application.tenancy import (
    ensure_tenant_admin_access,
    ensure_tenant_record_exists,
    raise_integrity_http_error,
    resolve_object_tenant_scope_ids_for_filter,
    resolve_tenant_write_id_for_filter,
)
from backend.app.domain.persons import (
    ContactCreate,
    ContactOrderUpdate,
    ContactPublic,
    ContactUpdate,
    CurrentIdentityUpdate,
    IdentityCreate,
    IdentityPublic,
    IdentityUpdate,
    PersonCreate,
    PersonPublic,
    PersonUpdate,
)
from backend.app.domain.users import UserPublic
from backend.app.ids import generate_ulid
from backend.app.infrastructure.database import execute_sql, fetch_all, fetch_one, get_session
from backend.app.infrastructure.mappers import contact_from_row, identity_from_row, person_from_row


PERSON_SELECT_COLUMNS = "id, tenant_id, current_identity_id, archived_at, created_at"
IDENTITY_SELECT_COLUMNS = """
id, tenant_id, person_id, last_name, first_name, middle_name, deactivated_at, archived_at, created_at
"""
CONTACT_SELECT_COLUMNS = """
id, tenant_id, person_id, identity_id, contact_type, value, label, sort_order, created_at
"""


def _person_not_found() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Person not found.")


def _identity_not_found() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Identity not found.")


def _contact_not_found() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found.")


def _read_person(session, *, person_id: str, tenant_scope_ids: list[str]):
    row = fetch_one(
        session,
        f"""
        SELECT {PERSON_SELECT_COLUMNS}
        FROM persons
        WHERE id = %s AND tenant_id = ANY(%s)
        """,
        (person_id, tenant_scope_ids),
    )
    if not row:
        raise _person_not_found()
    return row


def _read_identity(session, *, identity_id: str, tenant_scope_ids: list[str], person_id: str | None = None):
    person_clause = "AND person_id = %s" if person_id else ""
    params: tuple = (identity_id, tenant_scope_ids, person_id) if person_id else (identity_id, tenant_scope_ids)
    row = fetch_one(
        session,
        f"""
        SELECT {IDENTITY_SELECT_COLUMNS}
        FROM identities
        WHERE id = %s AND tenant_id = ANY(%s)
        {person_clause}
        """,
        params,
    )
    if not row:
        raise _identity_not_found()
    return row


def _read_contact(session, *, contact_id: str, tenant_scope_ids: list[str], person_id: str | None = None):
    person_clause = "AND person_id = %s" if person_id else ""
    params: tuple = (contact_id, tenant_scope_ids, person_id) if person_id else (contact_id, tenant_scope_ids)
    row = fetch_one(
        session,
        f"""
        SELECT {CONTACT_SELECT_COLUMNS}
        FROM contacts
        WHERE id = %s AND tenant_id = ANY(%s)
        {person_clause}
        """,
        params,
    )
    if not row:
        raise _contact_not_found()
    return row


def _resolve_write_tenant(session, *, tenant_filter: str | None, current_user: UserPublic) -> str:
    tenant_id = resolve_tenant_write_id_for_filter(
        session,
        requested_scope=tenant_filter,
        current_user=current_user,
    )
    ensure_tenant_admin_access(session, current_user=current_user, tenant_id=tenant_id)
    return tenant_id


def list_persons(*, tenant_filter: str | None, current_user: UserPublic) -> list[PersonPublic]:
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
                f"""
                SELECT {PERSON_SELECT_COLUMNS}
                FROM persons
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def create_person(person: PersonCreate, *, current_user: UserPublic) -> PersonPublic:
    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="identities",
            record_id=person.current_identity_id,
            tenant_id=current_user.current_tenant_id,
            missing_message="Current identity does not exist.",
        )
        try:
            row = fetch_one(
                session,
                f"""
                INSERT INTO persons (id, tenant_id, current_identity_id)
                VALUES (%s, %s, %s)
                RETURNING {PERSON_SELECT_COLUMNS}
                """,
                (generate_ulid(), current_user.current_tenant_id, person.current_identity_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(exc, foreign_key_message="Current identity does not exist.")

        assert row is not None
        return person_from_row(row)


def read_person(person_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> PersonPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return person_from_row(_read_person(session, person_id=person_id, tenant_scope_ids=tenant_scope_ids))


def update_person(
    person_id: str,
    person: PersonUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> PersonPublic:
    with get_session() as session:
        tenant_id = _resolve_write_tenant(session, tenant_filter=tenant_filter, current_user=current_user)
        existing = _read_person(session, person_id=person_id, tenant_scope_ids=[tenant_id])
        provided_fields = getattr(person, "model_fields_set", getattr(person, "__fields_set__", set()))
        current_identity_id = (
            person.current_identity_id
            if "current_identity_id" in provided_fields
            else existing["current_identity_id"]
        )
        if current_identity_id:
            _read_identity(session, identity_id=current_identity_id, tenant_scope_ids=[tenant_id], person_id=person_id)

        row = fetch_one(
            session,
            f"""
            UPDATE persons
            SET current_identity_id = %s, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {PERSON_SELECT_COLUMNS}
            """,
            (current_identity_id, person_id, tenant_id),
        )
        session.commit()
        assert row is not None
        return person_from_row(row)


def delete_person(person_id: str, *, tenant_filter: str | None, current_user: UserPublic) -> None:
    with get_session() as session:
        tenant_id = _resolve_write_tenant(session, tenant_filter=tenant_filter, current_user=current_user)
        _read_person(session, person_id=person_id, tenant_scope_ids=[tenant_id])
        execute_sql(session, "DELETE FROM persons WHERE id = %s AND tenant_id = %s", (person_id, tenant_id))
        session.commit()


def set_person_archived(
    person_id: str,
    *,
    archived: bool,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> PersonPublic:
    with get_session() as session:
        tenant_id = _resolve_write_tenant(session, tenant_filter=tenant_filter, current_user=current_user)
        _read_person(session, person_id=person_id, tenant_scope_ids=[tenant_id])
        archived_expression = "COALESCE(archived_at, now())" if archived else "NULL"
        row = fetch_one(
            session,
            f"""
            UPDATE persons
            SET archived_at = {archived_expression}, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {PERSON_SELECT_COLUMNS}
            """,
            (person_id, tenant_id),
        )
        session.commit()
        assert row is not None
        return person_from_row(row)


def read_current_identity(
    person_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> IdentityPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        person = _read_person(session, person_id=person_id, tenant_scope_ids=tenant_scope_ids)
        if not person["current_identity_id"]:
            raise _identity_not_found()
        return identity_from_row(
            _read_identity(
                session,
                identity_id=str(person["current_identity_id"]),
                tenant_scope_ids=tenant_scope_ids,
                person_id=person_id,
            )
        )


def set_current_identity(
    person_id: str,
    selection: CurrentIdentityUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> IdentityPublic:
    with get_session() as session:
        tenant_id = _resolve_write_tenant(session, tenant_filter=tenant_filter, current_user=current_user)
        _read_person(session, person_id=person_id, tenant_scope_ids=[tenant_id])
        identity = _read_identity(
            session,
            identity_id=selection.identity_id,
            tenant_scope_ids=[tenant_id],
            person_id=person_id,
        )
        execute_sql(
            session,
            """
            UPDATE persons
            SET current_identity_id = %s, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            """,
            (selection.identity_id, person_id, tenant_id),
        )
        session.commit()
        return identity_from_row(identity)


def list_identities(*, tenant_filter: str | None, current_user: UserPublic) -> list[IdentityPublic]:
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
                f"""
                SELECT {IDENTITY_SELECT_COLUMNS}
                FROM identities
                WHERE tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (tenant_scope_ids,),
            )
        ]


def list_person_identities(
    person_id: str,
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
        _read_person(session, person_id=person_id, tenant_scope_ids=tenant_scope_ids)
        return [
            identity_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {IDENTITY_SELECT_COLUMNS}
                FROM identities
                WHERE person_id = %s AND tenant_id = ANY(%s)
                ORDER BY created_at DESC
                """,
                (person_id, tenant_scope_ids),
            )
        ]


def create_identity(
    identity: IdentityCreate,
    *,
    current_user: UserPublic,
    person_id: str | None = None,
) -> IdentityPublic:
    effective_person_id = person_id or identity.person_id
    if not effective_person_id:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Person is required.")

    identity_id = generate_ulid()
    with get_session() as session:
        ensure_tenant_record_exists(
            session,
            table="persons",
            record_id=effective_person_id,
            tenant_id=current_user.current_tenant_id,
            missing_message="Person does not exist.",
        )
        try:
            row = fetch_one(
                session,
                f"""
                INSERT INTO identities (id, tenant_id, person_id, last_name, first_name, middle_name)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING {IDENTITY_SELECT_COLUMNS}
                """,
                (
                    identity_id,
                    current_user.current_tenant_id,
                    effective_person_id,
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
                (identity_id, effective_person_id, current_user.current_tenant_id),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(exc, foreign_key_message="Person does not exist.")

        assert row is not None
        return identity_from_row(row)


def read_identity(
    identity_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
    person_id: str | None = None,
) -> IdentityPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        if person_id:
            _read_person(session, person_id=person_id, tenant_scope_ids=tenant_scope_ids)
        return identity_from_row(
            _read_identity(session, identity_id=identity_id, tenant_scope_ids=tenant_scope_ids, person_id=person_id)
        )


def update_identity(
    identity_id: str,
    identity: IdentityUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
    person_id: str | None = None,
) -> IdentityPublic:
    with get_session() as session:
        tenant_id = _resolve_write_tenant(session, tenant_filter=tenant_filter, current_user=current_user)
        existing = _read_identity(session, identity_id=identity_id, tenant_scope_ids=[tenant_id], person_id=person_id)
        provided_fields = getattr(identity, "model_fields_set", getattr(identity, "__fields_set__", set()))
        effective_person_id = identity.person_id if "person_id" in provided_fields else existing["person_id"]
        if person_id:
            effective_person_id = person_id
        _read_person(session, person_id=effective_person_id, tenant_scope_ids=[tenant_id])

        row = fetch_one(
            session,
            f"""
            UPDATE identities
            SET person_id = %s,
                last_name = %s,
                first_name = %s,
                middle_name = %s,
                updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {IDENTITY_SELECT_COLUMNS}
            """,
            (
                effective_person_id,
                identity.last_name.strip() if identity.last_name is not None else existing["last_name"],
                identity.first_name.strip() if identity.first_name is not None else existing["first_name"],
                (
                    identity.middle_name.strip()
                    if identity.middle_name
                    else (None if "middle_name" in provided_fields else existing["middle_name"])
                ),
                identity_id,
                tenant_id,
            ),
        )
        session.commit()
        assert row is not None
        return identity_from_row(row)


def delete_identity(
    identity_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
    person_id: str | None = None,
) -> None:
    with get_session() as session:
        tenant_id = _resolve_write_tenant(session, tenant_filter=tenant_filter, current_user=current_user)
        _read_identity(session, identity_id=identity_id, tenant_scope_ids=[tenant_id], person_id=person_id)
        execute_sql(session, "DELETE FROM identities WHERE id = %s AND tenant_id = %s", (identity_id, tenant_id))
        session.commit()


def set_identity_active_state(
    identity_id: str,
    *,
    active: bool,
    tenant_filter: str | None,
    current_user: UserPublic,
    person_id: str | None = None,
) -> IdentityPublic:
    with get_session() as session:
        tenant_id = _resolve_write_tenant(session, tenant_filter=tenant_filter, current_user=current_user)
        _read_identity(session, identity_id=identity_id, tenant_scope_ids=[tenant_id], person_id=person_id)
        expression = "NULL" if active else "COALESCE(deactivated_at, now())"
        row = fetch_one(
            session,
            f"""
            UPDATE identities
            SET deactivated_at = {expression}, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {IDENTITY_SELECT_COLUMNS}
            """,
            (identity_id, tenant_id),
        )
        session.commit()
        assert row is not None
        return identity_from_row(row)


def set_identity_archived(
    identity_id: str,
    *,
    archived: bool,
    tenant_filter: str | None,
    current_user: UserPublic,
    person_id: str | None = None,
) -> IdentityPublic:
    with get_session() as session:
        tenant_id = _resolve_write_tenant(session, tenant_filter=tenant_filter, current_user=current_user)
        _read_identity(session, identity_id=identity_id, tenant_scope_ids=[tenant_id], person_id=person_id)
        expression = "COALESCE(archived_at, now())" if archived else "NULL"
        row = fetch_one(
            session,
            f"""
            UPDATE identities
            SET archived_at = {expression}, updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {IDENTITY_SELECT_COLUMNS}
            """,
            (identity_id, tenant_id),
        )
        session.commit()
        assert row is not None
        return identity_from_row(row)


def list_contacts(*, tenant_filter: str | None, current_user: UserPublic) -> list[ContactPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return [
            contact_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {CONTACT_SELECT_COLUMNS}
                FROM contacts
                WHERE tenant_id = ANY(%s)
                ORDER BY person_id ASC, sort_order ASC, created_at ASC
                """,
                (tenant_scope_ids,),
            )
        ]


def list_person_contacts(
    person_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
    identity_id: str | None = None,
) -> list[ContactPublic]:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        _read_person(session, person_id=person_id, tenant_scope_ids=tenant_scope_ids)
        identity_clause = "AND identity_id = %s" if identity_id else "AND identity_id IS NULL"
        params = (person_id, tenant_scope_ids, identity_id) if identity_id else (person_id, tenant_scope_ids)
        if identity_id:
            _read_identity(session, identity_id=identity_id, tenant_scope_ids=tenant_scope_ids, person_id=person_id)
        return [
            contact_from_row(row)
            for row in fetch_all(
                session,
                f"""
                SELECT {CONTACT_SELECT_COLUMNS}
                FROM contacts
                WHERE person_id = %s
                  AND tenant_id = ANY(%s)
                  {identity_clause}
                ORDER BY sort_order ASC, created_at ASC
                """,
                params,
            )
        ]


def create_contact(
    person_id: str,
    contact: ContactCreate,
    *,
    current_user: UserPublic,
    identity_id: str | None = None,
) -> ContactPublic:
    with get_session() as session:
        _read_person(session, person_id=person_id, tenant_scope_ids=[current_user.current_tenant_id])
        if identity_id:
            _read_identity(
                session,
                identity_id=identity_id,
                tenant_scope_ids=[current_user.current_tenant_id],
                person_id=person_id,
            )
        try:
            row = fetch_one(
                session,
                f"""
                INSERT INTO contacts (id, tenant_id, person_id, identity_id, contact_type, value, label, sort_order)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING {CONTACT_SELECT_COLUMNS}
                """,
                (
                    generate_ulid(),
                    current_user.current_tenant_id,
                    person_id,
                    identity_id,
                    contact.contact_type.strip(),
                    contact.value.strip(),
                    contact.label.strip() if contact.label else None,
                    contact.sort_order,
                ),
            )
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise_integrity_http_error(exc, foreign_key_message="Person or identity does not exist.")

        assert row is not None
        return contact_from_row(row)


def read_contact(
    contact_id: str,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
    person_id: str | None = None,
) -> ContactPublic:
    with get_session() as session:
        tenant_scope_ids = resolve_object_tenant_scope_ids_for_filter(
            session,
            requested_scope=tenant_filter,
            current_user=current_user,
        )
        return contact_from_row(
            _read_contact(session, contact_id=contact_id, tenant_scope_ids=tenant_scope_ids, person_id=person_id)
        )


def update_contact(
    contact_id: str,
    contact: ContactUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
    person_id: str | None = None,
) -> ContactPublic:
    with get_session() as session:
        tenant_id = _resolve_write_tenant(session, tenant_filter=tenant_filter, current_user=current_user)
        existing = _read_contact(session, contact_id=contact_id, tenant_scope_ids=[tenant_id], person_id=person_id)
        provided_fields = getattr(contact, "model_fields_set", getattr(contact, "__fields_set__", set()))
        row = fetch_one(
            session,
            f"""
            UPDATE contacts
            SET contact_type = %s,
                value = %s,
                label = %s,
                sort_order = %s,
                updated_at = now()
            WHERE id = %s AND tenant_id = %s
            RETURNING {CONTACT_SELECT_COLUMNS}
            """,
            (
                contact.contact_type.strip() if contact.contact_type is not None else existing["contact_type"],
                contact.value.strip() if contact.value is not None else existing["value"],
                (
                    contact.label.strip()
                    if contact.label
                    else (None if "label" in provided_fields else existing["label"])
                ),
                contact.sort_order if contact.sort_order is not None else existing["sort_order"],
                contact_id,
                tenant_id,
            ),
        )
        session.commit()
        assert row is not None
        return contact_from_row(row)


def delete_contact(contact_id: str, *, tenant_filter: str | None, current_user: UserPublic, person_id: str | None = None) -> None:
    with get_session() as session:
        tenant_id = _resolve_write_tenant(session, tenant_filter=tenant_filter, current_user=current_user)
        _read_contact(session, contact_id=contact_id, tenant_scope_ids=[tenant_id], person_id=person_id)
        execute_sql(session, "DELETE FROM contacts WHERE id = %s AND tenant_id = %s", (contact_id, tenant_id))
        session.commit()


def update_person_contact_order(
    person_id: str,
    order: ContactOrderUpdate,
    *,
    tenant_filter: str | None,
    current_user: UserPublic,
) -> list[ContactPublic]:
    with get_session() as session:
        tenant_id = _resolve_write_tenant(session, tenant_filter=tenant_filter, current_user=current_user)
        _read_person(session, person_id=person_id, tenant_scope_ids=[tenant_id])
        for item in order.contacts:
            contact_row = _read_contact(session, contact_id=item.contact_id, tenant_scope_ids=[tenant_id], person_id=person_id)
            execute_sql(
                session,
                """
                UPDATE contacts
                SET sort_order = %s, updated_at = now()
                WHERE id = %s AND tenant_id = %s
                """,
                (item.sort_order, contact_row["id"], tenant_id),
            )
        session.commit()

        return list_person_contacts(person_id, tenant_filter=tenant_id, current_user=current_user)
