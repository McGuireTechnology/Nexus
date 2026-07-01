# Census Diagram

```mermaid
flowchart LR
	subgraph PERSONS["PERSONS"]
		PERSONS_id["id PK"]
		PERSONS_tenant_id["tenant_id FK"]
		PERSONS_current_identity_id["current_identity_id FK"]
	end

	subgraph IDENTITIES["IDENTITIES"]
		IDENTITIES_id["id PK"]
		IDENTITIES_tenant_id["tenant_id FK"]
		IDENTITIES_person_id["person_id FK"]
	end

	subgraph SCHOOLS["SCHOOLS"]
		SCHOOLS_id["id PK"]
		SCHOOLS_tenant_id["tenant_id FK"]
	end

	subgraph SCHOOL_YEARS["SCHOOL_YEARS"]
		SCHOOL_YEARS_id["id PK"]
		SCHOOL_YEARS_tenant_id["tenant_id FK"]
	end

	subgraph SCHOOL_CALENDARS["SCHOOL_CALENDARS"]
		SCHOOL_CALENDARS_id["id PK"]
		SCHOOL_CALENDARS_tenant_id["tenant_id FK"]
		SCHOOL_CALENDARS_school_id["school_id FK"]
		SCHOOL_CALENDARS_calendar_id["calendar_id FK"]
	end

	subgraph SCHOOL_ENROLLMENTS["SCHOOL_ENROLLMENTS"]
		SCHOOL_ENROLLMENTS_id["id PK"]
		SCHOOL_ENROLLMENTS_tenant_id["tenant_id FK"]
		SCHOOL_ENROLLMENTS_person_id["person_id FK"]
		SCHOOL_ENROLLMENTS_calendar_id["calendar_id FK"]
	end

	subgraph SCHOOL_EMPLOYMENTS["SCHOOL_EMPLOYMENTS"]
		SCHOOL_EMPLOYMENTS_id["id PK"]
		SCHOOL_EMPLOYMENTS_tenant_id["tenant_id FK"]
		SCHOOL_EMPLOYMENTS_person_id["person_id FK"]
	end

	subgraph SCHOOL_EMPLOYMENT_ASSIGNMENTS["SCHOOL_EMPLOYMENT_ASSIGNMENTS"]
		SCHOOL_EMPLOYMENT_ASSIGNMENTS_id["id PK"]
		SCHOOL_EMPLOYMENT_ASSIGNMENTS_tenant_id["tenant_id FK"]
		SCHOOL_EMPLOYMENT_ASSIGNMENTS_person_id["person_id FK"]
		SCHOOL_EMPLOYMENT_ASSIGNMENTS_school_id["school_id FK"]
	end

	PERSONS_current_identity_id --> IDENTITIES_id
	IDENTITIES_person_id --> PERSONS_id
	SCHOOL_ENROLLMENTS_person_id --> PERSONS_id
	SCHOOL_EMPLOYMENTS_person_id --> PERSONS_id
	SCHOOL_EMPLOYMENT_ASSIGNMENTS_person_id --> PERSONS_id

	SCHOOL_CALENDARS_school_id --> SCHOOLS_id
	SCHOOL_CALENDARS_calendar_id --> SCHOOL_YEARS_id
	SCHOOL_ENROLLMENTS_calendar_id --> SCHOOL_CALENDARS_id
	SCHOOL_EMPLOYMENT_ASSIGNMENTS_school_id --> SCHOOLS_id
```
