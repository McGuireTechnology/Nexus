# School Years

Schema: `census`

`school_years` defines tenant-scoped academic year windows.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `name` | `varchar(120)` | Yes | Year name |
| `start_date` | `date` | Yes | Start date |
| `end_date` | `date` | Yes | End date |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Unique: (`tenant_id`, `name`)
- Foreign key:
  - `tenant_id -> platform.tenants.id`
- Check:
  - `end_date >= start_date`

## Relationships

- One tenant has many school years.
- One school year can be referenced by many school calendars.
