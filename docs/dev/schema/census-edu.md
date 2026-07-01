# Census Edu Schema

Census Edu is no longer modeled as a separate PostgreSQL schema.

Education records are now part of the `census` namespace and documented on [Census](/dev/schema/census).

Merged tables:

- `census.schools`
- `census.school_years`
- `census.school_calendars`
- `census.school_enrollments`
- `census.school_employments`
- `census.school_employment_assignments`
