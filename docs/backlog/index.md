# Backlog

This section contains the backlog of planned work, ideas, and feature requests for the Nexus project.

- Add backlog items here as new entries.
- Use this page to track upcoming improvements and enhancements.

## Security backlog

- Remove insecure default secrets from `compose.yaml`, including `POSTGRES_PASSWORD` and `JWT_SECRET_KEY`.
- Require secure production environment values and use Docker secrets / secret management instead of repo defaults.
- Replace `localStorage` bearer token storage in `frontend/src/App.vue` with a more secure mechanism such as HttpOnly secure cookies, or otherwise harden against XSS.
- Pin frontend dependency versions instead of using `latest` in `frontend/package.json`.
- Add browser security headers through Traefik or FastAPI middleware: `Strict-Transport-Security`, `Content-Security-Policy`, `X-Frame-Options`, etc.
- Run dependency vulnerability audits for both Python and JavaScript dependencies.
