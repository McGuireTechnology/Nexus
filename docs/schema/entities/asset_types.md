# Asset Types

Schema: `assets`

`asset_types` defines tenant-scoped asset categories used by models.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `name` | `varchar(120)` | Yes | Type name scoped to tenant |
| `end_of_support_label` | `varchar(120)` | No | Optional support lifecycle label |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Unique: (`tenant_id`, `name`)
- Foreign key:
	- `tenant_id -> platform.tenants.id`

## Relationships

- One tenant has many asset types.
- One asset type can be used by many `assets.asset_models` rows.
