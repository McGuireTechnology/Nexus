# Schools

Schema: `census`

`schools` stores tenant-scoped school records.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `name` | `varchar(120)` | Yes | School name |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Unique: (`tenant_id`, `name`)
- Foreign key:
  - `tenant_id -> platform.tenants.id`

## Relationships

- One tenant has many schools.
- One school can have many school calendars.
- One school can have many school employment assignments.
