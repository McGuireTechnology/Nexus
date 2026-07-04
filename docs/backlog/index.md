# Backlog

This page contains the backlog of planned work, ideas, and feature requests for the Nexus project.

For security-specific work, see the [Security Backlog](security).

## Working backlog

### Nexus platform expansion

![Status](https://img.shields.io/badge/Status-In%20progress-blue)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

Core platform expansion. This item represents the foundational work to support the expanded Nexus feature set across core domains.

### Documentation and deployment updates

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-Medium-yellow)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

Docs and deploy guidance. Continue improving project documentation and deployment references to reflect Nexus changes.

### Repository health and next work review

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

Repo review follow-up. After the API and shell restructuring, the next work should harden the platform, finish current cleanup, and turn broad endpoint coverage into polished workflows.

- Add automated validation: introduce backend route/import tests, migration smoke tests, frontend build checks, and a repeatable script that can run before release commits.
- Clean generated artifacts and ignores: confirm `__pycache__`, `.pytest_cache`, frontend/docs build output, and local dependency folders are ignored and keep the workspace free of generated files.
- Update docs taxonomy: refresh README and developer docs so modules read as System, Projects, Education, Assets, Census, Configurations, and Locations; remove stale Census Edu, Users-only, Service-module, Directory, Access, Workspace, and API Suite language where it no longer matches the product.
- Complete frontend endpoint workflows: build real UI for issue comments, attachments, links, history, activity, watchers, issue catalog objects, configuration relationships, person identity contacts, contact ordering, school lifecycle actions, asset assignment close, and group memberships instead of only having API client coverage.
- Split the frontend shell: break the large `App.vue` surface into package navigation, context controls, auth/session, object workspace, and per-module feature components so future UI changes are easier to reason about.
- Make search functional: wire the global top-bar search and master-view search to actual filtering or query-backed results, including scoped context awareness.
- Audit API ownership and tags: verify every related-object endpoint is owned by the secondary object's package where intended and tagged as `<Package>: <Object>` for every referenced object.
- Harden tenancy and access control: add focused tests for tenant scope headers, current/default tenant/project/school preferences, admin-only writes, group memberships, and Global tenant visibility.
- Normalize REST conventions: finish aligning `PUT` versus `PATCH`, lifecycle actions, list/read/create/update/delete shape, and related-resource delete URLs across modules.
- Improve object detail experiences: add related-record panes, lifecycle action buttons, archive/restore visibility, empty states, and edit/create modes consistently across all master/detail pages.
- Decide the Apple client path: either define the Apple app as an active client with a short roadmap or keep it explicitly minimal so it does not drift as an unexplained project artifact.
- Expand seed/demo data: provide useful tenants, projects, schools, calendars, people, assets, issues, and relationships so the UI can be reviewed without manual data entry.

### July workflow polish and operational readiness

![Status](https://img.shields.io/badge/Status-Planned-lightgrey)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--04-4b5563)

July platform polish. Build on the package navigation, componentized shell, and release validation work by turning broad coverage into dependable operator workflows.

- Finish package landing pages for System, Projects, Education, Assets, Census, Configurations, and Locations with counts, recent activity, and direct create actions.
- Wire global and workspace search to real filtered results, including tenant, project, school, and calendar context.
- Add inspector/edit sheets for the remaining object workspaces so create, update, archive, restore, and related-record flows feel consistent across modules.
- Complete `/me` portal workflows for default context preferences, active session visibility, and user-facing account settings.
- Add frontend regression coverage around navigation, context controls, asset model/detail splits, auth expiry behavior, and package landing pages.
- Expand release validation to run docs builds, backend import checks, migration graph checks, and frontend builds in one command before version tags.
- Refresh seed data for realistic July demo paths across projects, issues, assets, people, schools, tenants, groups, locations, and configuration items.
- Review accessibility and keyboard flow for popover menus, drawers, object cards, detail panes, and sheet controls.

### Backend API refinement

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-Low-brightgreen)
![Impact](https://img.shields.io/badge/Impact-Medium-orange)
![Created](https://img.shields.io/badge/Created-2026--06--23-4b5563)

API modularization and consistency. Split backend route adapters, application services, domain schemas, tenancy and auth helpers, and infrastructure row mappers into focused modules with stable import surfaces.

### Expired token session-state handling

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--24-4b5563)

Auth UX reliability. Ensure expired or invalid tokens immediately clear local auth state, redirect users to sign-in, and show a clear session-expired message instead of appearing signed in.

### Asset domain first-class object migration

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--24-4b5563)

Assets domain restructuring. Replace legacy asset transactions with first-class `Asset Circulation` and `Asset Repair` objects across frontend workflows, backend APIs, and database schema.

### Users module group and membership management

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--25-4b5563)

Users module expansion. Added first-class User Groups and User Group Membership management across database schema, backend APIs, and frontend workflows.

### Tenant-scoped write consistency and schema documentation

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--25-4b5563)

Tenant consistency and docs expansion. Ensured school-domain create flows honor selected tenant scope, corrected tenant assignment drift for seeded records, and published comprehensive per-table schema documentation.

### Responsive shell and object workspace navigation

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--27-4b5563)

Frontend information architecture. Added switchable sidebar/top-bar navigation, tenant and user menu placement, card-first master views, inline detail panes, and related-object shortcuts that move focus to the linked object type master view.

### Object editor sheets and frontend clean architecture

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--28-4b5563)

Frontend object workflow consolidation. Added sheet-based object editing for assets and asset models, generalized split master/detail object views across modules, introduced URL-focused object selection routes, and split frontend helpers into shared, infrastructure, application, feature, and component layers.

### Issue parent model

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--28-4b5563)

Service module foundation. Introduced a parent Issue model with service request, known problem, incident, post-incident analysis, change, and repair subtypes. Added list and create flows for the parent issue workspace and service subtypes. Asset repairs now write through this parent issue model while preserving repair-specific asset and location fields.

### Projects module

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--06--28-4b5563)

Project service organization. Added Projects as the core organizing object for issues, associated issues to projects, and seeded Technology Service and Maintenance Service as shared service projects.

### Education module API expansion

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--01-4b5563)

Education backend consolidation. Moved school-related route adapters into the `education` API package, expanded education LCRUD and lifecycle endpoints, added school grade levels and employment assignment types, and documented the package boundary.

### System API and frontend navigation consolidation

![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Urgency](https://img.shields.io/badge/Urgency-High-orange)
![Impact](https://img.shields.io/badge/Impact-High-red)
![Created](https://img.shields.io/badge/Created-2026--07--03-4b5563)

System and API-suite consolidation. Folded users, groups, tenants, sessions, preferences, and health into the `system` API package; added key-backed school context objects; expanded `/me` context endpoints; and reworked the frontend shell around package navigation pages, categorized popovers, context filters, and compact master/detail workspaces.
