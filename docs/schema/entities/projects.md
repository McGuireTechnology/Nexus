# Projects

Schema: `public`

`projects` is the planning and grouping container for issue work.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `name` | `text` | Yes | Project name |
| `description` | `text` | No | Project details |
| `archived_at` | `timestamptz` | No | Archive timestamp |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign key:
  - `tenant_id -> platform.tenants.id`
- Unique:
  - (`tenant_id`, `name`)
- Check constraints:
  - `char_length(name) > 0`

## Relationships

- One tenant has many projects.
- One project can be referenced by many issues through `issues.project_id`.
- One project can group many assets through `assets.project_id`.
- One project can scope many groups through `user_groups.project_id`.
