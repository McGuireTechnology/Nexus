# Nexus

by McGuire Technology

Nexus is a modular operations platform by McGuire Technology.

## Technology Stack and Features

- Postgres Database
- FastAPI Backend
  - Alembic Migrations
- Vue / Vite Frontend
  - Shadcn Foundation for Design
- VitePress Docs
- Docker Compose Containerization
- Traefik Reverse Proxy

## Modules

- Assets
- Census
- Census Edu
- Users

## Local Secrets Setup

Nexus requires explicit secrets for local and production runs. Do not rely on placeholder values.

1. Copy environment template:

```sh
cp .env.example .env
```

1. Generate strong local secrets:

```sh
openssl rand -base64 24
openssl rand -base64 48
```

1. Put those values into `POSTGRES_PASSWORD` and `JWT_SECRET_KEY` in `.env`, and keep `DATABASE_URL` in sync with the same database password.

## Production Secret Storage

For production, use Docker secret files and the Compose production overlay instead of repo-managed values.

- Guide: `docs/guide/production-secrets.md`
- Overlay: `compose.prod.yaml`
