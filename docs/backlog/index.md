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

System and API-suite consolidation. Folded users, groups, tenants, sessions, preferences, and health into the `system` API package; added key-backed tenant/project/school context objects; expanded `/me` context endpoints; and reworked the frontend shell around package navigation pages, categorized popovers, context filters, and compact master/detail workspaces.
