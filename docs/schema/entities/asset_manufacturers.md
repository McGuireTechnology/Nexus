# Manufacturers

Schema: `assets`

`asset_manufacturers` stores tenant-scoped manufacturer records referenced by asset models.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `name` | `varchar(120)` | Yes | Manufacturer name scoped to tenant |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Unique: (`tenant_id`, `name`)
- Foreign key:
	- `tenant_id -> platform.tenants.id`

## Relationships

- One tenant has many manufacturers.
- One manufacturer can be referenced by many `assets.asset_models` rows.
