# Identities

Schema: `census`

`identities` stores name identity records attached to persons.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `person_id` | `char(26)` | Yes | Referenced person |
| `first_name` | `text` | Yes | Given name |
| `middle_name` | `text` | No | Optional middle name |
| `last_name` | `text` | Yes | Family name |
| `deactivated_at` | `timestamptz` | No | Deactivation timestamp |
| `archived_at` | `timestamptz` | No | Archive timestamp |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
  - `tenant_id -> platform.tenants.id`
  - `person_id -> census.persons.id` (`ON DELETE CASCADE`)

## Relationships

- One person can have many identity rows over time.
- Persons can point to one identity as current via `persons.current_identity_id`.
- One identity can have many contact records.
