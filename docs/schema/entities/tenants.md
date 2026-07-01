# Tenants

Schema: `platform`

`tenants` defines the platform security boundary used across domain schemas.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `name` | `varchar(120)` | Yes | Tenant display name (unique) |
| `tenant_admin_group_id` | `char(26)` | Yes | Canonical admin group for this tenant |
| `tenant_users_group_id` | `char(26)` | Yes | Canonical users group for this tenant |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Unique: `name`
- Foreign keys:
	- `id -> platform.user_groups.id`
	- `tenant_admin_group_id -> platform.user_groups.id`
	- `tenant_users_group_id -> platform.user_groups.id`

## Relationships

- One tenant has many `platform.user_groups` rows.
- One tenant has many `platform.user_group_memberships` rows.
- One tenant designates one admin group and one users group.
