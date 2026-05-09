# SportsHub API

A REST API for sports team-matching and venue-booking.
Built with **APIFlask**, **SQLAlchemy 2.x**, **PostgreSQL 16**, and **Flask-JWT-Extended**.

---

## 🚀 Quick Start — The Easiest Way (Docker)

> **Think of Docker like a magic box.** You press one button and it sets up the database, runs the backend, and fills it with demo data — all automatically. You don't need to install Python or PostgreSQL yourself.

### What you need first

| Tool | Why you need it | Download |
|---|---|---|
| **Docker Desktop** | Runs the backend + database in one command | [docker.com/get-started](https://www.docker.com/get-started/) |
| **Node.js 20+** | Runs the Angular frontend | [nodejs.org](https://nodejs.org/) |
| **Git** | To download this project | [git-scm.com](https://git-scm.com/) |

### Step 1 — Download the project

Open a terminal (PowerShell on Windows) and run:

```bash
git clone <your-repo-url> StanMalita
cd StanMalita
```

> 💡 If you already downloaded it, just `cd` into the folder where this README lives.

### Step 2 — Start the backend

```bash
docker compose up --build
```

> ☕ This takes **1–3 minutes** the first time (it's downloading things). After that it's fast.

When you see something like `Running on http://0.0.0.0:5000` — **it's ready!**

| What | URL |
|---|---|
| API | http://localhost:5000 |
| Interactive API Docs (Swagger) | http://localhost:5000/docs |

### Step 3 — Start the frontend

Open a **second terminal** window (keep the first one running Docker!) and run:

```bash
cd sportshub-frontend
npm install
npm start
```

> 💡 `npm install` only needs to run once — skip it next time.

When you see `Local: http://localhost:4200/` — **open that link in your browser!**

### Step 4 — Log in

Use one of these demo accounts:

| Email | Password | What they can do |
|---|---|---|
| `admin@sportshub.local` | `Admin1234!` | Everything (admin) |
| `player1@sportshub.local` | `Demo1234!` | Regular user |
| `captain1@sportshub.local` | `Demo1234!` | Run a team |
| `owner1@sportshub.local` | `Demo1234!` | Own a venue |

---

## 🔁 Starting it again next time

You don't need to rebuild anything. Just:

```bash
# Terminal 1 — backend
docker compose up

# Terminal 2 — frontend
cd sportshub-frontend
npm start
```

---

## 💻 Quick Start (Local — no Docker)

Use this if you don't want Docker or already have PostgreSQL installed.

### What you need

- Python 3.12+
- PostgreSQL 16 running locally

### Steps

```bash
# 1. Create a virtual environment (like a sandbox for Python packages)
python -m venv .venv

# 2. Activate it
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

# 3. Install Python packages
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Open .env in a text editor and fill in:
#   DATABASE_URL  →  your Postgres connection string
#   SECRET_KEY    →  any long random string (32+ chars)
#   JWT_SECRET_KEY → any other long random string

# 5. (Optional) Start Postgres with Docker if you don't have it installed
docker run -d --name pg-sportshub \
  -e POSTGRES_USER=sportshub \
  -e POSTGRES_PASSWORD=sportshub \
  -e POSTGRES_DB=sportshub \
  -p 5432:5432 postgres:16

# 6. Create the database tables
flask --app wsgi db upgrade

# 7. Fill the database with demo data
flask --app wsgi seed

# 8. Start the API server
flask --app wsgi run
```

The API will be at **http://localhost:5000**.

---

## 🖥️ Frontend (Angular 20)

The `sportshub-frontend/` folder is the web interface that talks to this API.

### Start the frontend

```bash
cd sportshub-frontend
npm install        # first time only
npm start          # starts at http://localhost:4200
```

The frontend automatically sends all `/api` requests to the backend at `http://localhost:5000` — no CORS configuration needed in development.

### Production build

```bash
cd sportshub-frontend
npm run build
# Output goes to: sportshub-frontend/dist/sportshub-frontend/
```

---

## 🧪 Running Tests

```bash
# Unit tests (no database needed)
pytest tests/unit/ -v

# Integration tests (requires Postgres running)
pytest tests/integration/ -v

# All tests with coverage report
pytest --cov=app --cov-report=term-missing
```

---

## 📁 Project Layout

```
StanMalita/
├── app/
│   ├── __init__.py          # App factory
│   ├── config.py            # Dev / Test / Prod config
│   ├── extensions.py        # db, jwt, cors, etc.
│   ├── auth/                # Register, login, refresh, logout, /me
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
│   ├── models/              # SQLAlchemy models
│   ├── core/                # Errors, pagination, logging, security, geo
│   └── seeds/seed.py        # Demo data
├── migrations/              # Alembic (Flask-Migrate)
├── sportshub-frontend/      # Angular 20 SPA
├── tests/
│   ├── unit/
│   └── integration/
├── .env.example             # ← copy this to .env and fill it in
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## 🔐 Auth Flow

```
POST /api/v1/auth/register   → 201 { id, email, full_name, roles, ... }
POST /api/v1/auth/login      → 200 { access_token, refresh_token }
GET  /api/v1/auth/me         → 200 { id, email, roles, ... }
POST /api/v1/auth/refresh    → 200 { access_token, refresh_token }  (rotates!)
POST /api/v1/auth/logout     → 204 (revokes refresh + blocklists access)
```

- **Access tokens** expire in **15 minutes**
- **Refresh tokens** expire in **7 days** and are single-use (rotated on every call)

---

## 📋 Endpoint List

All endpoints are under `/api/v1/`. Full interactive docs: `http://localhost:5000/docs`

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

## 🔧 Angular Integration Guide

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

### Pagination Shape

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
getUsers(page = 1, perPage = 20): Observable<PageResponse<User>> {
  return this.http.get<PageResponse<User>>(`/api/v1/users?page=${page}&per_page=${perPage}`);
}
```

### Error Envelope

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

## ⚙️ Environment Variables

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

## 🗄️ Migrations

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

> **Note:** The initial migration enables the `btree_gist` PostgreSQL extension required for booking overlap prevention. Always run migrations on Postgres — SQLite is for unit tests only.

---

## 🔒 Security Notes

- Passwords: **Argon2id** (argon2-cffi)
- JWT access tokens: **15 min** expiry, blocklisted on logout
- JWT refresh tokens: **7 day** expiry, single-use rotation, stored as SHA-256 hash
- Rate limiting: `/auth/login` (5/min), `/auth/register` (3/min)
- CORS: explicit origin allowlist from env
- Ownership: bookings, reviews, profiles enforce `user_id == current user`
- Review gate: can only review users you shared a **completed** match with; venues require a **confirmed past booking**

---

## 📚 Design Spec & Plan

- [Design Spec](docs/superpowers/specs/2026-05-09-sportshub-backend-design.md)
- [Backend Implementation Plan](docs/superpowers/plans/2026-05-09-sportshub-backend.md)
- [Frontend Implementation Plan](docs/superpowers/plans/2026-05-09-sportshub-frontend.md)
