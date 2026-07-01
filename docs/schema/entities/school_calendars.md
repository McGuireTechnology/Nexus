# School Calendars

Schema: `census`

`school_calendars` links schools to school years with a named calendar record.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `school_id` | `char(26)` | Yes | Referenced school |
| `calendar_id` | `char(26)` | Yes | Referenced school year |
| `name` | `varchar(120)` | Yes | Calendar label |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
  - `tenant_id -> platform.tenants.id`
  - `school_id -> census.schools.id` (`ON DELETE CASCADE`)
  - `calendar_id -> census.school_years.id` (`ON DELETE RESTRICT`)

## Relationships

- One school can have many school calendars.
- One school year can be used by many school calendars.
- One school calendar can have many enrollments.
