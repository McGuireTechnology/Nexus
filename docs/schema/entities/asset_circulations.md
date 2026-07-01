# Asset Circulations

Schema: `assets`

`asset_circulations` stores event history for asset movement and custody confirmation.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `asset_id` | `char(26)` | Yes | Referenced asset |
| `circulation_type` | `text` | Yes | Event type |
| `person_id` | `char(26)` | No | Optional holder/recipient/assignee person |
| `location_id` | `char(26)` | No | Optional related location |
| `occurred_at` | `timestamptz` | Yes | Event timestamp |
| `notes` | `text` | No | Optional operator notes |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
	- `tenant_id -> platform.tenants.id`
	- `asset_id -> assets.assets.id`
	- `person_id -> census.persons.id`
	- `location_id -> locations.locations.id`
- Check:
	- `circulation_type` is one of:
		- `issued_to_person`
		- `returned_from_person`
		- `moved_to_location`
		- `received_at_location`
		- `location_confirmation`

## Relationships

- One tenant has many circulation events.
- One asset can have many circulation events over time.
- `person_id` represents the holder/recipient/assignee when a circulation event is person-scoped.
- Circulation events can optionally reference a person, a location, or both depending on event type.
