# School Enrollments

Schema: `census`

`school_enrollments` links persons to school calendars.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `person_id` | `char(26)` | Yes | Enrolled person |
| `calendar_id` | `char(26)` | Yes | Referenced school calendar |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
  - `tenant_id -> platform.tenants.id`
  - `person_id -> census.persons.id` (`ON DELETE CASCADE`)
  - `calendar_id -> census.school_calendars.id` (`ON DELETE CASCADE`)

## Relationships

- One person can have many enrollment rows.
- One school calendar can have many enrolled persons.
