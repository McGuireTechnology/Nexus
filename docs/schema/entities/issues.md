# Issues

Schema: `public`

`issues` is the base work item record, similar to a Jira issue, used as the shared lifecycle container for service and repair work.

## Columns

| Column | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | `char(26)` | Yes | Primary key (ULID) |
| `tenant_id` | `char(26)` | Yes | Owning tenant |
| `project_id` | `char(26)` | No | Optional project grouping |
| `issue_type` | `text` | Yes | Work-item category |
| `title` | `text` | Yes | Short summary |
| `description` | `text` | No | Long-form details |
| `status` | `text` | Yes | Lifecycle state |
| `priority` | `text` | Yes | Priority band |
| `opened_at` | `timestamptz` | Yes | Open timestamp |
| `closed_at` | `timestamptz` | No | Close timestamp |
| `created_at` | `timestamptz` | Yes | Creation timestamp |
| `updated_at` | `timestamptz` | Yes | Last update timestamp |

## Keys And Constraints

- Primary key: `id`
- Foreign keys:
	- `tenant_id -> platform.tenants.id`
	- `project_id -> public.projects.id` (`ON DELETE SET NULL`)
- Check constraints:
	- `char_length(title) > 0`
	- `closed_at IS NULL OR closed_at >= opened_at`
	- `issue_type` in:
		- `known_problem`
		- `service_request`
		- `change`
		- `post_incident_analysis`
		- `incident`
		- `repair`
	- `status` in:
		- `open`
		- `in_progress`
		- `resolved`
		- `cancelled`
	- `priority` in:
		- `low`
		- `normal`
		- `high`
		- `critical`

## Relationships

- One tenant has many issues.
- One project can group many issues.
- One issue can have one related repair detail row via `assets.asset_repairs.issue_id`.

## Jira-Style Modeling Notes

- `issues` is the canonical work item, regardless of subtype.
- `issue_type` is the equivalent of Jira issue type.
- `status` and `priority` are intentionally constrained enums to enforce consistent workflows.
- Subtype tables should attach to `issues.id` for domain-specific fields, while lifecycle remains on the parent issue.
