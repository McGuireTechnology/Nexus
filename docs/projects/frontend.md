# Frontend

Default Vue/Vite project.

## Development

```sh
npm install
npm run frontend:dev
```

The app will be available at the local URL printed by Vite.

## Root Redirects

When users land on the frontend root path `/`, the app redirects based on local auth state:

- signed out users go to the docs URL
- signed in users go to `/dashboard`

By default, the docs URL is `http://docs.localhost`. Override it with `VITE_DOCS_URL` when the docs are hosted somewhere else.

## Docker

The frontend can also run behind Traefik in the Compose stack:

```sh
docker compose up --build frontend traefik
```

By default, the app is routed at `http://app.localhost`.

The docs top navigation links to `http://app.localhost/signin`. Successful sign in and sign up flows land on `/dashboard`.

## User Management

The frontend includes sign up and sign in flows at `/signin`, a signed-in dashboard at `/dashboard`, and authenticated user listing flows at `/users`. The app stores the bearer token in browser local storage and sends it to the API when loading `/users`.

## Asset Management

The frontend includes authenticated asset listing and creation flows at `/assets`. Assets start with `id`, `name`, and `serial_number`.

Set `VITE_API_BASE_URL` for non-default API hosts. If it is not set, the app uses `http://api.localhost`.
