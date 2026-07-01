# User Groups

Schema: `platform`

`user_groups` stores tenant-scoped role or access groups.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `project_id` | `char(26)` | No | Optional project scope |
| `name` | `varchar(120)` | Yes | Group name scoped to tenant |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Unique partial index: (`tenant_id`, `name`) where `project_id IS NULL`
- Unique partial index: (`tenant_id`, `project_id`, `name`) where `project_id IS NOT NULL`
- Foreign key:
	- `tenant_id -> platform.tenants.id`
	- `project_id -> public.projects.id` (`ON DELETE SET NULL`)

## Relationships

- One tenant has many groups.
- One project can scope many groups.
- One group can have many memberships in `platform.user_group_memberships`.
- Tenants reference specific groups via `tenant_admin_group_id` and `tenant_users_group_id`.
