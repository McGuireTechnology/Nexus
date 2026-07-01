# School Employments

Schema: `census`

`school_employments` tracks employment windows for persons in school-domain context.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `person_id` | `char(26)` | Yes | Employee person |
| `start_date` | `date` | Yes | Employment start |
| `end_date` | `date` | No | Employment end |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
  - `tenant_id -> platform.tenants.id`
  - `person_id -> census.persons.id` (`ON DELETE CASCADE`)
- Check:
  - `end_date IS NULL OR end_date >= start_date`

## Relationships

- One person can have many employment windows.
