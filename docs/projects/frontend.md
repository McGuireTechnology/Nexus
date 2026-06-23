# Frontend

Default Vue/Vite project.

## Development

```sh
npm install
npm run frontend:dev
```

The app will be available at the local URL printed by Vite.

## Docker

The frontend can also run behind Traefik in the Compose stack:

```sh
docker compose up --build frontend traefik
```

By default, the app is routed at `http://app.localhost`.
