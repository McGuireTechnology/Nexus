# School Employment Assignments

Schema: `census`

`school_employment_assignments` places a person into a specific school for a date window.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `person_id` | `char(26)` | Yes | Assigned person |
| `school_id` | `char(26)` | Yes | Target school |
| `start_date` | `date` | Yes | Assignment start |
| `end_date` | `date` | No | Assignment end |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
  - `tenant_id -> platform.tenants.id`
  - `person_id -> census.persons.id` (`ON DELETE CASCADE`)
  - `school_id -> census.schools.id` (`ON DELETE CASCADE`)
- Check:
  - `end_date IS NULL OR end_date >= start_date`

## Relationships

- One person can have many school assignments.
- One school can have many assigned persons.
