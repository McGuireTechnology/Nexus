# Persons

Schema: `census`

`persons` is the root person record used by identity, enrollment, and employment tables.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `current_identity_id` | `char(26)` | No | Optional current identity pointer |
| `archived_at` | `timestamptz` | No | Archive timestamp |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
	- `tenant_id -> platform.tenants.id`
	- `current_identity_id -> census.identities.id` (`ON DELETE SET NULL`)

## Relationships

- One tenant has many persons.
- One person can have many identity records.
- One person can have many contact records.
- One person can appear in many school enrollments.
- One person can appear in many school employments and assignments.
