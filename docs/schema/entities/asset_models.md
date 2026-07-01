# Asset Models

Schema: `assets`

`asset_models` defines catalog-level model records used by asset inventory rows.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `manufacturer_id` | `char(26)` | Yes | Referenced manufacturer |
| `asset_type_id` | `char(26)` | Yes | Referenced asset type |
| `name` | `text` | Yes | Model name |
| `tracking_type` | `text` | Yes | `serialized` or `countable` |
| `end_of_support` | `date` | No | Optional support end date |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
	- `tenant_id -> platform.tenants.id`
	- `manufacturer_id -> assets.asset_manufacturers.id`
	- `asset_type_id -> assets.asset_types.id`
- Check:
	- `tracking_type IN ('serialized', 'countable')`

## Relationships

- One tenant has many asset models.
- One manufacturer can be referenced by many models.
- One asset type can be referenced by many models.
- One model can be referenced by many `assets.assets` rows.
