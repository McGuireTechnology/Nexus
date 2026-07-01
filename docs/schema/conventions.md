# Schema Conventions

Schema entity pages describe current Nexus table intent and relationship boundaries.

- IDs are ULIDs stored as `char(26)` unless noted otherwise.
- Tenant-owned rows include `tenant_id`.
- `created_at` and `updated_at` timestamps are expected on mutable tables.
- Foreign-key notes use the target table and delete behavior when it matters.
