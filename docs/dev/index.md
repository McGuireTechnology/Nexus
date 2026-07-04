# Dev Docs

Developer reference pages for Nexus internals, schema, and module boundaries.

## Database Schema

Nexus is moving from a single `public` schema toward multiple PostgreSQL schemas.
The first extracted namespace is `platform`, which backs the System module with users, tenants, auth tokens, sessions, preferences, and group-based authorization.

- Full schema snapshot: [Database Schema Snapshot](/dev/schema)
- System account schema: [System Users](/dev/schema/users)
- System tenancy schema: [System Tenants](/dev/schema/tenants)
- Projects schema: [Projects](/dev/schema/work)
- Education records: [Education Records](/dev/schema/census#education-records)
- Assets schema: [Assets](/dev/schema/assets)
- Census schema: [Census](/dev/schema/census)
- Configurations schema: [Configurations](/dev/schema/configurations)
- Locations schema: [Locations](/dev/schema/locations)

## Notes

The focused schema pages are aligned to recent Alembic migrations and module boundaries. Use the full snapshot page when you need an exhaustive, table-by-table view.
