# User Group Memberships

Schema: `platform`

`user_group_memberships` links platform users to tenant groups.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Tenant scope for the membership |
| `user_id` | `char(26)` | Yes | Member user |
| `user_group_id` | `char(26)` | Yes | Target group |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Unique: (`tenant_id`, `user_id`)
- Unique: (`tenant_id`, `user_group_id`)
- Foreign keys:
	- `tenant_id -> platform.tenants.id`
	- `user_id -> platform.users.id` (`ON DELETE CASCADE`)
	- `user_group_id -> platform.user_groups.id` (`ON DELETE CASCADE`)

## Relationships

- Many memberships can point to one user.
- Many memberships can point to one group.
- Memberships enforce tenant-scoped assignment between users and groups.
