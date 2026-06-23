# Backend

Default FastAPI project.

## Development

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm run backend:dev
```

The API will be available at `http://127.0.0.1:8000`.

## Docker

The backend can also run behind Traefik in the Compose stack:

```sh
docker compose up --build backend postgres traefik
```

By default, the API is routed at `http://api.localhost`.

The container receives `DATABASE_URL` from Compose and waits for PostgreSQL to become healthy before starting. The default local connection string is:

```txt
postgresql://assets:assets_dev_password@postgres:5432/assets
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

The backend uses OAuth2 password bearer tokens. Users can sign in with either their username or email address plus a password. User IDs and token IDs are ULIDs, and passwords are hashed with Argon2id before they are stored.

Default API routes:

- `POST /auth/signup` creates a user and returns a bearer token.
- `POST /auth/token` signs in with OAuth2 form fields `username` and `password`.
- `POST /auth/signout` revokes the current bearer token.
- `GET /auth/me` returns the authenticated user.
- `GET /users` returns user objects for authenticated requests.

The initial Alembic migration creates the `users` and `revoked_tokens` tables. Primary keys and token IDs use ULIDs.

## Assets

Assets are authenticated API resources with an ULID `id`, `name`, and `serial_number`.

Default asset routes:

- `GET /assets` returns asset objects for authenticated requests.
- `POST /assets` creates an asset with `name` and `serial_number`.
