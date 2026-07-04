# Backlog

This page contains planned work, follow-up issues, and feature requests for the Nexus project.

For security-specific work, see the [Security Backlog](security).

## Working backlog

### Frontend endpoint workflow completion

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: turn broad API client coverage into real operator workflows.

Scope:

- Add UI for issue comments, attachments, links, history, activity, watchers, and issue catalog objects.
- Add UI for configuration relationships, person identity contacts, contact ordering, school lifecycle actions, asset assignment close, and group memberships.
- Keep create, update, archive, restore, and related-record actions consistent across object workspaces.

### Object detail and inspector experiences

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: make master/detail pages feel complete instead of list-only.

Scope:

- Add related-record panes, lifecycle action buttons, archive/restore visibility, empty states, and edit/create modes.
- Finish inspector/edit sheets for remaining object workspaces.
- Review keyboard flow through object cards, detail panes, and sheet controls.

### Package landing pages

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Medium-yellow)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: give each package a useful first screen for navigation and triage.

Scope:

- Finish landing pages for System, Projects, Education, Assets, Census, Configurations, and Locations.
- Include counts, recent activity, and direct create actions.
- Keep package navigation aligned with the current module taxonomy.

### Search implementation

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: make global and workspace search return useful, context-aware results.

Scope:

- Wire the global top-bar search to filtered or query-backed results.
- Wire master-view search to object-specific filtering.
- Respect tenant, project, school, and calendar context when searching.

### Release validation expansion

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: provide one repeatable pre-release command that catches common regressions.

Scope:

- Add backend route/import tests and application router coverage.
- Add migration graph smoke tests.
- Add frontend production build checks.
- Add docs build validation to the release script.

### Frontend regression coverage

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Medium-yellow)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: protect high-traffic UI flows from release-to-release drift.

Scope:

- Cover package navigation, context controls, asset model/detail splits, auth expiry behavior, and package landing pages.
- Add accessibility checks for popover menus, drawers, object cards, detail panes, and sheet controls.
- Keep Playwright or equivalent browser coverage runnable from release validation.

### API ownership and REST consistency audit

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Medium-yellow)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: make route ownership, tags, verbs, and related-resource shapes predictable.

Scope:

- Verify related-object endpoints are owned by the intended secondary object's package.
- Ensure route tags follow the `<Package>: <Object>` convention.
- Normalize `PUT` versus `PATCH`, lifecycle actions, list/read/create/update/delete shapes, and related-resource delete URLs.

### Tenancy and access-control hardening

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: verify scoped access stays correct as modules expand.

Scope:

- Add focused tests for tenant scope headers and Global tenant visibility.
- Cover current/default tenant, project, and school preferences.
- Cover admin-only writes and group membership boundaries.

### Documentation taxonomy refresh

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Medium-yellow)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: keep README and developer docs aligned with current Nexus modules.

Scope:

- Use System, Projects, Education, Assets, Census, Configurations, and Locations language consistently.
- Remove stale Census Edu, Users-only, Service-module, Directory, Access, Workspace, and API Suite language where it no longer matches the product.
- Keep schema and package boundary docs synchronized with route ownership.

### Seed and demo data refresh

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Medium-yellow)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: make the UI reviewable without manual setup.

Scope:

- Add realistic tenants, projects, schools, calendars, people, assets, issues, and relationships.
- Include groups, locations, and configuration items.
- Ensure demo paths exercise July package navigation and object detail workflows.

### `/me` portal workflow completion

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Medium-yellow)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: make user-facing account and context controls dependable.

Scope:

- Complete default context preference workflows.
- Add active session visibility.
- Finish account settings flows exposed through the user portal.

### Workspace cleanup and generated file hygiene

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Low-brightgreen)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: keep the repository clean after tests, docs builds, and frontend builds.

Scope:

- Confirm `__pycache__`, `.pytest_cache`, frontend/docs build output, and local dependency folders are ignored.
- Keep generated files out of release commits unless they are intentional lockfiles or fixtures.

### Apple client path decision

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Low-brightgreen)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Outcome: clarify whether the Apple app is an active client or a deliberately minimal project artifact.

Scope:

- Define a short Apple client roadmap if the app remains active.
- Document the minimal/supporting role if it is not on the near-term roadmap.

### Nexus platform expansion

![Status](https://img.shields.io/badge/Status-In%20progress-blue)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

Outcome: continue the foundational work needed to support the expanded Nexus feature set across core domains.

Scope:

- Keep shared platform patterns stable as modules mature.
- Fold completed expansion work into narrower follow-up issues when it becomes actionable.

### Documentation and deployment updates

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Medium-yellow)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

Outcome: keep project documentation and deployment references current.

Scope:

- Refresh deploy guidance when infrastructure or module boundaries change.
- Link release validation expectations from developer docs.

## Completed backlog

### Backend API refinement

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-Low-brightgreen)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

Outcome: split backend route adapters, application services, domain schemas, tenancy and auth helpers, and infrastructure row mappers into focused modules with stable import surfaces.

### Expired token session-state handling

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--24-4b5563)

Outcome: invalid or expired tokens clear local auth state, redirect users to sign-in, and show a clear session-expired message.

### Asset domain first-class object migration

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--24-4b5563)

Outcome: replaced legacy asset transactions with first-class `Asset Circulation` and `Asset Repair` objects across frontend workflows, backend APIs, and database schema.

### Users module group and membership management

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--25-4b5563)

Outcome: added first-class User Groups and User Group Membership management across database schema, backend APIs, and frontend workflows.

### Tenant-scoped write consistency and schema documentation

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--25-4b5563)

Outcome: ensured school-domain create flows honor selected tenant scope, corrected tenant assignment drift for seeded records, and published comprehensive per-table schema documentation.

### Responsive shell and object workspace navigation

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--27-4b5563)

Outcome: added switchable sidebar/top-bar navigation, tenant and user menu placement, card-first master views, inline detail panes, and related-object shortcuts.

### Object editor sheets and frontend clean architecture

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--28-4b5563)

Outcome: added sheet-based object editing for assets and asset models, generalized split master/detail object views, introduced URL-focused object selection routes, and split frontend helpers into shared, infrastructure, application, feature, and component layers.

### Issue parent model

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--28-4b5563)

Outcome: introduced a parent Issue model with service request, known problem, incident, post-incident analysis, change, and repair subtypes.

### Projects module

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--28-4b5563)

Outcome: added Projects as the core organizing object for issues and seeded Technology Service and Maintenance Service as shared service projects.

### Education module API expansion

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--01-4b5563)

Outcome: moved school-related route adapters into the `education` API package, expanded education LCRUD and lifecycle endpoints, added school grade levels and employment assignment types, and documented the package boundary.

### System API and frontend navigation consolidation

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--03-4b5563)

Outcome: folded users, groups, tenants, sessions, preferences, and health into the `system` API package; added key-backed school context objects; expanded `/me` context endpoints; and reworked the frontend shell around package navigation pages, categorized popovers, context filters, and compact master/detail workspaces.
