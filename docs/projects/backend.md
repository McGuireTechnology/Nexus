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
