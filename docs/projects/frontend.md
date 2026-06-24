# Frontend

Vue/Vite frontend for Nexus by McGuire Technology.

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

Assets is a Nexus module. The frontend includes authenticated asset model listing and creation flows at `/asset-models`. Asset models start with `id`, `name`, and `tracking_type`.

The frontend also includes authenticated asset listing and creation flows at `/assets`. Assets start with `id`, `model_id`, `name`, nullable `serial_number`, and `quantity`. Serialized models collect serial numbers; countable models collect quantities.

The frontend includes authenticated asset assignment flows at `/asset-assignments`. Assignments connect an asset to either a person or location with a start date and optional end date.

The frontend includes authenticated asset transaction flows at `/asset-transactions`. Transactions record events such as giving an asset to a person, moving or receiving it into a location, maintenance, and physical location confirmations.

## Location Management

Locations is a Nexus module. The frontend includes authenticated location type listing and creation flows at `/location-types`. Location types start with `id` and `name`.

The frontend also includes authenticated location listing and creation flows at `/locations`. Locations start with `id`, `parent_id`, `name`, and `type_id`.

## Census

Census is a Nexus module. The frontend includes authenticated person listing and creation flows at `/persons`. Persons start with `id` and `current_identity_id`.

The frontend includes authenticated identity listing and creation flows at `/identities`. Identities start with `id`, `person_id`, `last_name`, `first_name`, and `middle_name`.

## Census Edu

Census Edu is a Nexus module. The frontend includes authenticated school listing and creation flows at `/schools`. Schools start with `id` and `name`.

The frontend includes authenticated school year listing and creation flows at `/school-years`. School years start with `id`, `name`, `start`, and `end`.

The frontend includes authenticated school calendar listing and creation flows at `/school-calendars`. School calendars start with `id`, `school_id`, `calendar_id`, and `name`.

The frontend includes authenticated school enrollment listing and creation flows at `/school-enrollments`. School enrollments start with `id`, `person_id`, and `calendar_id`.

## Users

Users is a Nexus module. User records can reference a Census person through `person_id`.

Set `VITE_API_BASE_URL` for non-default API hosts. If it is not set, the app uses `http://api.localhost`.
