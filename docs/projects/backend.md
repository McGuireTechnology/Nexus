# Backend

FastAPI backend for Nexus by McGuire Technology.

## Development

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm run backend:dev
```

The API will be available at `http://127.0.0.1:8000`.

## Architecture

The backend follows a hexagonal layout:

- `backend/app/main.py` is the FastAPI composition root.
- `backend/app/api/` contains the HTTP API composition router and focused FastAPI route modules.
- `backend/app/application/` contains use-case services such as authentication and tenancy rules.
- `backend/app/domain/` contains request and response schemas used by the API boundary.
- `backend/app/infrastructure/` contains infrastructure adapters, including SQL session helpers and row mappers.
- `backend/app/core/` contains runtime configuration and platform constants.

Route handlers should stay thin and delegate business rules to `application` modules. Domain-specific API modules should live under `backend/app/api/` and be included by the HTTP composition router. Database access helpers and SQL row mapping should stay behind `infrastructure` so future persistence changes do not leak into the HTTP layer.

System, authentication, tenant, user, asset, census, location, and school endpoints are split into focused `backend/app/api/` modules. `backend/app/api/router.py` is now a composition router that includes those domain-specific route adapters.

Asset workflows such as manufacturers, asset types, asset models, assets, assignments, circulations, and repairs now live in `backend/app/application/assets/`. HTTP routes pass simple boundary inputs such as the current user and selected tenant filter into those use cases instead of resolving tenant scope, enforcing asset rules, and writing SQL inline.

Asset API routes are grouped under `backend/app/api/assets/` by catalog, inventory, assignments, circulations, and repairs.

Census and location workflows now live in `backend/app/application/census.py` and `backend/app/application/locations.py` with matching route adapters in `backend/app/api/`.

School workflows now live in `backend/app/application/schools/` with matching route adapters in `backend/app/api/schools/`.

Tenant workflows now live in `backend/app/application/tenants.py` with matching route adapters in `backend/app/api/tenants.py`.

User, group, and membership workflows now live in `backend/app/application/users.py` with matching route adapters in `backend/app/api/users.py`.

Auth concerns now live in `backend/app/application/auth/` and tenancy helpers now live in `backend/app/application/tenancy/`. SQL row mappers are split by domain under `backend/app/infrastructure/mappers/`.

## Docker

The backend can also run behind Traefik in the Compose stack:

```sh
docker compose up --build backend postgres traefik
```

By default, the API is routed at `http://api.localhost`.

The container receives `DATABASE_URL` from Compose and waits for PostgreSQL to become healthy before starting. The default local connection string is:

```txt
postgresql://nexus:nexus_dev_password@postgres:5432/nexus
```

## Database Migrations

The backend uses Alembic for database migrations. The backend Docker container runs migrations automatically before starting the API:

```sh
alembic upgrade head
```

For local development, set `DATABASE_URL` and run the same command before starting the backend.

You can also run migrations through npm:

```sh
npm run backend:migrate
```

## Authentication

The backend uses OAuth2 password bearer tokens. Users can sign in with either their username or email address plus a password. User IDs and token IDs are ULIDs, and passwords are hashed with Argon2id before they are stored. Users belong to the Users module and can reference a Census person through `person_id`.

Default API routes:

- `POST /auth/signup` creates a user and returns a bearer token.
- `POST /auth/token` signs in with OAuth2 form fields `username` and `password`.
- `POST /auth/signout` revokes the current bearer token.
- `GET /auth/me` returns the authenticated user.
- `GET /users` returns user objects for authenticated requests.

The initial Alembic migration creates the `users` and `revoked_tokens` tables. Primary keys and token IDs use ULIDs.

## Assets

Assets is a Nexus module. Asset models are authenticated API resources with an ULID `id`, `name`, and `tracking_type`. Tracking type is either `serialized` or `countable`.

Assets are authenticated API resources with an ULID `id`, required `model_id`, `name`, nullable `serial_number`, and `quantity`. Serialized assets require a serial number and always use quantity `1`. Countable assets do not use serial numbers and can store quantities greater than one.

Asset assignments are authenticated API resources with an ULID `id`, `asset_id`, either `person_id` or `location_id`, `start_date`, and nullable `end_date`.

Asset circulations are authenticated API resources with an ULID `id`, `asset_id`, `circulation_type`, optional `person_id`, optional `location_id`, `occurred_at`, and optional `notes`. Supported circulation types include issuing an asset to a person, returning it, moving it to a location, receiving it at a location, and location confirmation.

Asset repairs are authenticated API resources with an ULID `id`, `asset_id`, `title`, optional `description`, optional `location_id`, `priority`, `status`, `reported_at`, and nullable `resolved_at`.

Most object list endpoints include records from the selected tenant scope plus shared root-tenant catalog records where those records can be referenced by tenant-owned objects.

Default asset routes:

- `GET /asset-models` returns asset model objects for authenticated requests.
- `POST /asset-models` creates an asset model with `name` and `tracking_type`.
- `GET /assets` returns asset objects for authenticated requests.
- `POST /assets` creates an asset with `model_id`, `name`, and either `serial_number` or `quantity` depending on the model tracking type.
- `GET /asset-assignments` returns asset assignment objects for authenticated requests.
- `POST /asset-assignments` creates an assignment for a person or location.
- `GET /asset-circulations` returns asset circulation objects for authenticated requests.
- `POST /asset-circulations` creates an asset circulation event.
- `GET /asset-repairs` returns asset repair objects for authenticated requests.
- `POST /asset-repairs` creates an asset repair record.

## Locations

Locations is a Nexus module. Location types are authenticated API resources with an ULID `id` and `name`.

Locations are authenticated API resources with an ULID `id`, nullable `parent_id`, `name`, and required `type_id`.

Default location routes:

- `GET /location-types` returns location type objects for authenticated requests.
- `POST /location-types` creates a location type with `name`.
- `GET /locations` returns location objects for authenticated requests.
- `POST /locations` creates a location with `parent_id`, `name`, and `type_id`.

## Census

Census is a Nexus module. Persons are authenticated API resources with an ULID `id` and nullable `current_identity_id`.

Identities are authenticated API resources with an ULID `id`, `person_id`, `last_name`, `first_name`, and optional `middle_name`.

Default person and identity routes:

- `GET /persons` returns person objects for authenticated requests.
- `POST /persons` creates a person.
- `GET /identities` returns identity objects for authenticated requests.
- `POST /identities` creates an identity for an existing person.

## Census Edu

Census Edu is a Nexus module. Schools are authenticated API resources with an ULID `id` and `name`.

School years are authenticated API resources with an ULID `id`, `name`, `start`, and `end`.

School calendars are authenticated API resources with an ULID `id`, `school_id`, `calendar_id`, and `name`. The `calendar_id` references a school year.

School enrollments are authenticated API resources with an ULID `id`, `person_id`, and `calendar_id`. The `calendar_id` references a school calendar.

Default Census Edu routes:

- `GET /schools` returns school objects for authenticated requests.
- `POST /schools` creates a school with `name`.
- `GET /school-years` returns school year objects for authenticated requests.
- `POST /school-years` creates a school year with `name`, `start`, and `end`.
- `GET /school-calendars` returns school calendar objects for authenticated requests.
- `POST /school-calendars` creates a school calendar with `school_id`, `calendar_id`, and `name`.
- `GET /school-enrollments` returns school enrollment objects for authenticated requests.
- `POST /school-enrollments` creates a school enrollment with `person_id` and `calendar_id`.
