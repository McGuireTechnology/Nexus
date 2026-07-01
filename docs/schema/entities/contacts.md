# Contacts

Schema: `census`

`contacts` stores contact details attached to a person and optionally one of that person's identities.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `person_id` | `char(26)` | Yes | Referenced person |
| `identity_id` | `char(26)` | No | Optional referenced identity |
| `contact_type` | `varchar(80)` | Yes | Contact type |
| `value` | `varchar(255)` | Yes | Contact value |
| `label` | `varchar(120)` | No | Display label |
| `sort_order` | `integer` | Yes | Person-level display order |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
  - `tenant_id -> platform.tenants.id`
  - `person_id -> census.persons.id` (`ON DELETE CASCADE`)
  - `identity_id -> census.identities.id` (`ON DELETE CASCADE`)
- Check constraints:
  - `char_length(contact_type) > 0`
  - `char_length(value) > 0`

## Relationships

- One person has many contacts.
- One identity can have many identity-specific contacts.
