# Asset Assignments

Schema: `assets`

`asset_assignments` tracks ownership windows for assets by person or by location.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `asset_id` | `char(26)` | Yes | Referenced asset |
| `person_id` | `char(26)` | No | Recipient person (exclusive with `location_id`) |
| `location_id` | `char(26)` | No | Recipient location (exclusive with `person_id`) |
| `start_date` | `date` | Yes | Assignment start |
| `end_date` | `date` | No | Assignment end |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
	- `tenant_id -> platform.tenants.id`
	- `asset_id -> assets.assets.id`
	- `person_id -> census.persons.id`
	- `location_id -> locations.locations.id`
- Checks:
	- Exactly one of `person_id` or `location_id` is set.
	- `end_date IS NULL OR end_date >= start_date`.

## Relationships

- One tenant has many assignment rows.
- One asset can have many assignment rows over time.
- Assignments can point to either a person or a location, but not both.
