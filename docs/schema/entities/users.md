# Users

Schema: `platform`

`users` is the platform-global account table used for authentication.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `username` | `text` | Yes | Login identifier (unique) |
| `email` | `text` | Yes | Contact/login identifier (unique) |
| `password_hash` | `text` | Yes | Argon2id hash |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Unique: `username`
- Unique: `email`

## Relationships

- One user can belong to many tenant groups through `platform.user_group_memberships`.
- Users are platform-global and are not directly tenant-owned in this model.
