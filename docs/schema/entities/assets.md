# Assets

Schema: `assets`

`assets` is the inventory table for tracked asset instances or quantities.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `model_id` | `char(26)` | Yes | Referenced asset model |
| `project_id` | `char(26)` | No | Optional project grouping |
| `status_id` | `char(26)` | No | Optional lifecycle status |
| `name` | `text` | Yes | Asset display name |
| `serial_number` | `text` | No | Required by serialized model workflows |
| `quantity` | `integer` | Yes | Count for countable model workflows |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
	- `tenant_id -> platform.tenants.id`
	- `model_id -> assets.asset_models.id`
	- `project_id -> public.projects.id` (`ON DELETE SET NULL`)
	- `status_id -> assets.asset_statuses.id`
- Check:
	- `quantity > 0`

## Relationships

- One tenant has many assets.
- One model can have many asset inventory rows.
- One project can group many assets.
- One status can be applied to many assets.
- One asset can have many assignments and circulation rows.
