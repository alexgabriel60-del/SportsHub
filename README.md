# SportsHub API

A production-minded REST API for sports team-matching and venue-booking. Built with **APIFlask**, **SQLAlchemy 2.x**, **PostgreSQL 16**, and **Flask-JWT-Extended**.

---

## Quick Start (Docker — recommended)

```bash
# 1. Clone or download the project
cd StanMalita

# 2. Start everything (runs migrations + seed automatically)
docker compose up --build

# API:     http://localhost:5000
# Swagger: http://localhost:5000/docs
# OpenAPI: http://localhost:5000/openapi.json
```

Default credentials after seed:
| Email | Password | Role |
|---|---|---|
| `admin@sportshub.local` | `Admin1234!` | admin |
| `player1@sportshub.local` | `Demo1234!` | user |
| `captain1@sportshub.local` | `Demo1234!` | user, team_captain |
| `owner1@sportshub.local` | `Demo1234!` | user |

---

## Quick Start (Local)

### Prerequisites
- Python 3.12+
- PostgreSQL 16 running locally (or via Docker)

```bash
# 1. Create virtualenv
python -m venv .venv

# Windows PowerShell:
.venv\Scripts\Activate.ps1

# macOS/Linux:
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment
cp .env.example .env
# Edit .env and set DATABASE_URL, SECRET_KEY, JWT_SECRET_KEY

# 4. Start a local Postgres instance (optional — if not already running)
docker run -d --name pg-sportshub \
  -e POSTGRES_USER=sportshub \
  -e POSTGRES_PASSWORD=sportshub \
  -e POSTGRES_DB=sportshub \
  -p 5432:5432 postgres:16

# 5. Run migrations
flask --app wsgi db upgrade

# 6. Seed demo data
flask --app wsgi seed

# 7. Start development server
flask --app wsgi run
```

---

## Frontend (Angular 20)

The `sportshub-frontend/` folder contains the Angular 20 SPA that consumes this API.

### Prerequisites
- Node.js 20+
- npm 10+

### Start the dev server

```bash
cd sportshub-frontend
npm install        # first time only
npm start          # or: npx ng serve
```

Browse to **`http://localhost:4200`**.

The dev server proxies all `/api` requests to `http://localhost:5000` via `proxy.conf.json`, so no CORS configuration is needed in development.

### Full-stack (backend + frontend together)

```bash
# Terminal 1 — backend (Docker)
docker compose up

# Terminal 2 — frontend
cd sportshub-frontend
npm start
```

Or with local Flask:

```bash
# Terminal 1
flask --app wsgi run          # http://localhost:5000

# Terminal 2
cd sportshub-frontend
npm start                     # http://localhost:4200
```

### Production build

```bash
cd sportshub-frontend
npm run build
# Output: sportshub-frontend/dist/sportshub-frontend/
```

### Demo credentials (after seeding)

| Email | Password | Role |
|---|---|---|
| `admin@sportshub.local` | `Admin1234!` | admin |
| `player1@sportshub.local` | `Demo1234!` | user |
| `captain1@sportshub.local` | `Demo1234!` | user, team_captain |
| `owner1@sportshub.local` | `Demo1234!` | user |

---

## Running Tests

Unit tests (SQLite, no Postgres needed):
```bash
pytest tests/unit/ -v
```

Integration tests (require Postgres running):
```bash
pytest tests/integration/ -v
```

All tests with coverage:
```bash
pytest --cov=app --cov-report=term-missing
```

---

## Project Layout

```
sportshub/
├── app/
│   ├── __init__.py          # APIFlask app factory
│   ├── config.py            # Dev / Test / Prod config classes
│   ├── extensions.py        # db, migrate, jwt, limiter, cors singletons
│   ├── auth/                # Auth blueprint (register, login, refresh, logout, me)
│   ├── api/v1/
│   │   ├── users/           # User CRUD + password change
│   │   ├── sports/          # Sports listing + admin CRUD
│   │   ├── roles/           # Admin role assignment
│   │   ├── venues_fields/   # Venues + Fields + Slots
│   │   ├── teams/           # Teams + Members + Join Requests
│   │   ├── bookings/        # Bookings with overlap prevention
│   │   ├── matches/         # Matches + Participants + Matchmaking
│   │   ├── reviews/         # Reviews with participation gate
│   │   ├── favorites/       # User favorites
│   │   ├── notifications/   # In-app notifications
│   │   ├── achievements/    # Achievements system
│   │   ├── reports/         # Content reports
│   │   └── availability/    # User weekly availability
│   ├── models/              # SQLAlchemy models (one file per aggregate)
│   ├── core/                # errors, pagination, logging, security, geo
│   └── seeds/seed.py        # Demo data
├── migrations/              # Alembic (Flask-Migrate)
├── tests/
│   ├── unit/                # Pure unit tests (no DB)
│   └── integration/         # HTTP integration tests
├── .env.example
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## Auth Flow

```
POST /api/v1/auth/register        → 201 { id, email, full_name, roles, ... }
POST /api/v1/auth/login           → 200 { access_token, refresh_token }
GET  /api/v1/auth/me              → 200 { id, email, roles, ... }
POST /api/v1/auth/refresh         → 200 { access_token, refresh_token }  (rotates!)
POST /api/v1/auth/logout          → 204 (revokes refresh + blocklists access)
```

Access tokens expire in **15 minutes**. Refresh tokens expire in **7 days** and are single-use (rotation on every call).

---

## Endpoint List by Feature

All endpoints are under `/api/v1/`. Full docs at `http://localhost:5000/docs`.

### Auth
| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | — | Register |
| POST | `/auth/login` | — | Login |
| POST | `/auth/refresh` | refresh token | Rotate tokens |
| POST | `/auth/logout` | Bearer | Logout |
| GET | `/auth/me` | Bearer | Current user |

### Users
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/users` | Bearer | List (search, paginate) |
| GET | `/users/<id>` | Bearer | Get user |
| PATCH | `/users/<id>` | Bearer (self) | Update profile |
| POST | `/users/<id>/change-password` | Bearer (self) | Change password |
| DELETE | `/users/<id>` | Bearer (self) | Soft-delete |

### Sports
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/sports` | — | List sports |
| GET | `/sports/<id>` | — | Get sport |
| POST | `/sports` | admin | Create |
| PATCH | `/sports/<id>` | admin | Update |
| DELETE | `/sports/<id>` | admin | Delete |

### Venues & Fields
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/venues?lat=&lng=&radius_km=&sport_id=` | — | List venues |
| GET | `/venues/<id>` | — | Get venue |
| POST | `/venues` | Bearer | Create venue |
| PATCH | `/venues/<id>` | owner | Update venue |
| DELETE | `/venues/<id>` | owner | Soft-delete |
| GET | `/venues/<id>/fields` | — | List fields |
| POST | `/venues/<id>/fields` | owner | Add field |
| PATCH | `/fields/<id>` | owner | Update field |
| DELETE | `/fields/<id>` | owner | Soft-delete |
| GET | `/fields/<id>/slots` | — | List slots |
| POST | `/fields/<id>/slots` | owner | Add slot |
| DELETE | `/slots/<id>` | owner | Delete slot |

### Teams
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/teams?sport_id=&search=` | — | List teams |
| GET | `/teams/<id>` | — | Get team + members |
| POST | `/teams` | Bearer | Create team |
| PATCH | `/teams/<id>` | captain | Update |
| DELETE | `/teams/<id>` | captain | Soft-delete |
| POST | `/teams/<id>/join-requests` | Bearer | Request to join |
| GET | `/teams/<id>/join-requests` | captain | List pending requests |
| POST | `/teams/<id>/join-requests/<req>/approve` | captain | Approve |
| POST | `/teams/<id>/join-requests/<req>/reject` | captain | Reject |
| DELETE | `/teams/<id>/members/<user_id>` | self/captain | Leave or remove |

### Bookings
| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/bookings` | Bearer | Create booking (overlap-protected) |
| GET | `/bookings/me` | Bearer | My bookings |
| GET | `/bookings/fields/<id>?from=&to=` | — | Field bookings |
| POST | `/bookings/<id>/cancel` | owner | Cancel |

### Matches
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/matches/matchmaking?sport_id=&max_distance_km=&from=&to=` | Bearer | Personalized recommendations |
| GET | `/matches?sport_id=&status=` | — | List matches |
| GET | `/matches/<id>` | — | Get match + participants |
| POST | `/matches` | Bearer | Create match |
| POST | `/matches/<id>/join` | Bearer | Join match |
| POST | `/matches/<id>/leave` | Bearer | Leave match |
| PATCH | `/matches/<id>/status` | creator/admin | Update status |

### Reviews
| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/reviews/users` | Bearer | Review a user (match required) |
| POST | `/reviews/venues` | Bearer | Review a venue (booking required) |
| GET | `/reviews/users/<id>` | — | User reviews + average |
| GET | `/reviews/venues/<id>` | — | Venue reviews + average |

### Light Modules
| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/favorites` | Bearer | Add favorite |
| DELETE | `/favorites/<id>` | Bearer | Remove favorite |
| GET | `/favorites/me` | Bearer | My favorites |
| GET | `/notifications/me?unread=` | Bearer | My notifications |
| POST | `/notifications/<id>/read` | Bearer | Mark read |
| POST | `/notifications/read-all` | Bearer | Mark all read |
| GET | `/achievements` | — | List achievements |
| GET | `/achievements/users/<id>` | — | User achievements |
| POST | `/achievements` | admin | Create achievement |
| POST | `/achievements/grant/<user_id>/<code>` | admin | Grant to user |
| POST | `/reports` | Bearer | Submit report |
| GET | `/reports?status=` | admin | List reports |
| PATCH | `/reports/<id>` | admin | Resolve report |
| GET | `/users/<id>/availability` | — | Get availability |
| PUT | `/users/me/availability` | Bearer | Set weekly availability |

---

## Angular Integration Guide

### Auth Flow in Angular

```typescript
// 1. Login → store tokens in memory (not localStorage for security)
//    access_token  → used in Authorization: Bearer <token>
//    refresh_token → used to rotate on 401

// 2. HTTP interceptor:
//    - Attach Bearer access_token to every request
//    - On 401: call POST /auth/refresh → retry original request
//    - On refresh 401: redirect to /login

// 3. Route guards:
//    - AuthGuard: checks if access token is present (+ not expired via JWT decode)
//    - RoleGuard: checks roles claim in JWT payload
```

### Pagination Shape (drop-in for Angular Material)

```json
{
  "items": [...],
  "page": 1,
  "per_page": 20,
  "total": 137,
  "pages": 7
}
```

```typescript
// Angular service usage:
getUsers(page = 1, perPage = 20): Observable<PageResponse<User>> {
  return this.http.get<PageResponse<User>>(`/api/v1/users?page=${page}&per_page=${perPage}`);
}
```

### Error Envelope (map to reactive form errors)

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": {
      "email": ["Invalid email format"],
      "password": ["Must be at least 8 characters"]
    }
  }
}
```

```typescript
// Angular reactive form error mapping:
this.apiService.register(data).pipe(
  catchError(err => {
    const details = err.error?.error?.details || {};
    Object.keys(details).forEach(field => {
      this.form.get(field)?.setErrors({ server: details[field][0] });
    });
    return EMPTY;
  })
).subscribe(...);
```

### Recommended Angular Guards

```typescript
// auth.guard.ts
canActivate(): boolean {
  return this.authService.hasValidToken();
}

// role.guard.ts
canActivate(route: ActivatedRouteSnapshot): boolean {
  const requiredRoles: string[] = route.data['roles'];
  const userRoles: string[] = this.authService.getRoles();
  return requiredRoles.some(r => userRoles.includes(r));
}

// Usage in routing:
{ path: 'admin', component: AdminComponent,
  canActivate: [RoleGuard], data: { roles: ['admin'] } }
```

---

## Environment Variables

| Variable | Default | Required in Prod |
|---|---|---|
| `FLASK_ENV` | `development` | Yes (`production`) |
| `SECRET_KEY` | — | Yes (32+ chars) |
| `JWT_SECRET_KEY` | — | Yes (32+ chars) |
| `DATABASE_URL` | — | Yes |
| `CORS_ORIGINS` | — | Yes (comma-separated) |
| `JWT_ACCESS_TOKEN_MINUTES` | `15` | No |
| `JWT_REFRESH_TOKEN_DAYS` | `7` | No |
| `RATE_LIMIT_LOGIN` | `5/minute` | No |
| `RATE_LIMIT_REGISTER` | `3/minute` | No |
| `RATE_LIMIT_DEFAULT` | `100/minute` | No |
| `MATCH_WEIGHT_SKILL` | `0.5` | No |
| `MATCH_WEIGHT_DISTANCE` | `0.3` | No |
| `MATCH_WEIGHT_SCHEDULE` | `0.2` | No |

---

## Migrations

```bash
# Create a new migration after model changes:
flask --app wsgi db migrate -m "description"

# Apply migrations:
flask --app wsgi db upgrade

# Roll back one step:
flask --app wsgi db downgrade

# View migration history:
flask --app wsgi db history
```

> **First migration:** The initial migration enables the `btree_gist` PostgreSQL extension required for booking overlap prevention. Always apply migrations on Postgres — SQLite is for unit tests only.

---

## Security Notes

- Passwords: **Argon2id** (argon2-cffi)
- JWT access tokens: **15 min** expiry, blocklisted on logout
- JWT refresh tokens: **7 day** expiry, single-use rotation, stored as SHA-256 hash
- Rate limiting: `/auth/login` (5/min), `/auth/register` (3/min)
- CORS: explicit origin allowlist from env
- Ownership: bookings, reviews, profiles enforce `user_id == current user`
- Review gate: can only review users you shared a **completed** match with; venues require a **confirmed past booking**

---

## Design Spec & Plan

- [Design Spec](docs/superpowers/specs/2026-05-09-sportshub-backend-design.md)
- [Backend Implementation Plan](docs/superpowers/plans/2026-05-09-sportshub-backend.md)
- [Frontend Implementation Plan](docs/superpowers/plans/2026-05-09-sportshub-frontend.md)
