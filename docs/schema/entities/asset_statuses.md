# Asset Statuses

Schema: `assets`

`asset_statuses` defines tenant-scoped lifecycle state labels for assets.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `name` | `text` | Yes | Status label scoped to tenant |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Unique: (`tenant_id`, `name`)
- Foreign key:
	- `tenant_id -> platform.tenants.id`

## Relationships

- One tenant has many statuses.
- One status can be referenced by many `assets.assets` rows via `status_id`.

## Note

This entity is currently documented as part of the target schema model and may require migration work if not yet present in runtime tables.
