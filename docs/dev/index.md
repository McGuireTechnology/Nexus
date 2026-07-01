# Dev Docs

Developer reference pages for Nexus internals, schema, and module boundaries.

## Database Schema

Nexus is moving from a single `public` schema toward multiple PostgreSQL schemas.
The first extracted namespace is `platform`, which now models users, tenants, auth tokens, and group-based access control.

- Full schema snapshot: [Database Schema Snapshot](/dev/schema)
- Users schema: [Users](/dev/schema/users)
- Tenant and access boundary schema: [Tenants](/dev/schema/tenants)
- Census schema: [Census](/dev/schema/census)
- Location schema: [Locations](/dev/schema/locations)
- Asset schema: [Assets](/dev/schema/assets)
- Work management schema: [Work](/dev/schema/work)
- Service schema: [Service](/dev/schema/service)

## Notes

The focused schema pages are aligned to recent Alembic migrations and module boundaries. Use the full snapshot page when you need an exhaustive, table-by-table view.
