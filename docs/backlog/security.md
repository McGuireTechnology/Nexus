# Security Backlog

This page contains security-focused backlog items for the Nexus project.

## Working security items

### Default secrets hardening

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

Sensitive config hardening. Replace insecure defaults for `POSTGRES_PASSWORD` and `JWT_SECRET_KEY` with secure configuration practices.

### Production secret handling

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

Production secret handling. Ensure production deployments never depend on defaults and use secret storage rather than repo-managed values.

### Token storage security

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-Medium-yellow)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

Token storage security. Move authentication token storage to a more secure mechanism such as HttpOnly secure cookies or equivalent.

### Dependency version pinning

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Medium-yellow)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

Dependency stability and supply chain. Replace floating dependency versions in `frontend/package.json` with explicit version pins.

### Browser security headers

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Medium-yellow)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

Web app hardening. Add or enforce headers like `Strict-Transport-Security`, `Content-Security-Policy`, and `X-Frame-Options`.

### Dependency vulnerability audits

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Low-brightgreen)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

Dependency scanning. Perform dependency scanning and vulnerability audits for both backend and frontend packages.
