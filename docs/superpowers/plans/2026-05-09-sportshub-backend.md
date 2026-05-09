# SportsHub Backend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a production-minded Flask REST API for SportsHub — sports team-matching and venue-booking — wired for Angular consumption, with auth, RBAC, rate limiting, OpenAPI docs, tests, and Docker.

**Architecture:** APIFlask app factory with per-module Blueprint folders. Each module = `routes.py` (HTTP + OpenAPI) + `services.py` (business logic + transactions) + `repository.py` (DB queries) + `schemas.py` (Marshmallow validation). SQLAlchemy 2.x ORM, Alembic migrations via Flask-Migrate, PostgreSQL 16, JWT access+refresh, Argon2 passwords, Flask-Limiter on auth, structured JSON logs, centralized error envelope.

**Tech Stack:** Python 3.12 · APIFlask 2.x · SQLAlchemy 2.x · Flask-Migrate (Alembic) · psycopg 3 · Marshmallow · Flask-JWT-Extended · Flask-Limiter · argon2-cffi · pytest · Docker · PostgreSQL 16

**Reference:** See [design spec](../specs/2026-05-09-sportshub-backend-design.md) for entity/endpoint coverage matrix.

**Working directory:** repository root is `C:\Users\LENOVO\Desktop\Stuff\StanMalita`. All paths in this plan are relative to that root.

**Git note:** the user's CLAUDE.md says **never auto-commit**. Treat every "Commit" step as a checkpoint signal — surface a suggested commit message and **wait for the user** before running `git commit`. The user will commit themselves or tell you to.

---

## Phase 0 — Foundation

### Task 0.1: Repo skeleton + tooling

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `.env.example`
- Create: `requirements.txt`
- Create: `wsgi.py`
- Create: `app/__init__.py` (empty for now)
- Create: `tests/__init__.py` (empty)
- Create: `tests/conftest.py` (placeholder)

- [ ] **Step 1: Create `.gitignore`**

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/
.env
.env.*
!.env.example

# Tests / coverage
.pytest_cache/
.coverage
htmlcov/

# IDE
.vscode/
.idea/

# Claude / superpowers (per user CLAUDE.md)
CLAUDE.md
.claude/

# Docker / db
*.sqlite
*.db
postgres-data/

# Logs
*.log
```

- [ ] **Step 2: Create `requirements.txt`**

```
APIFlask==2.2.0
Flask==3.0.3
Flask-SQLAlchemy==3.1.1
Flask-Migrate==4.0.7
Flask-JWT-Extended==4.6.0
Flask-Limiter==3.8.0
Flask-Cors==4.0.1
SQLAlchemy==2.0.32
psycopg[binary]==3.2.1
marshmallow==3.21.3
argon2-cffi==23.1.0
python-dotenv==1.0.1
python-json-logger==2.0.7
email-validator==2.2.0

# tests / dev
pytest==8.3.2
pytest-cov==5.0.0
pytest-flask==1.3.0
factory-boy==3.3.1
faker==26.0.0
ruff==0.5.7
```

- [ ] **Step 3: Create `pyproject.toml`**

```toml
[tool.ruff]
line-length = 100
target-version = "py312"
extend-exclude = ["migrations"]

[tool.ruff.lint]
select = ["E", "F", "W", "I", "B", "UP", "S", "RUF"]
ignore = ["S101"]  # allow assert in tests

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S105", "S106"]  # hardcoded test passwords are fine

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra --strict-markers"
markers = [
    "integration: needs a real Postgres container",
]
```

- [ ] **Step 4: Create `.env.example`**

```dotenv
# Flask
FLASK_ENV=development
SECRET_KEY=change-me-in-prod-please-32-chars-min
APP_NAME=SportsHub

# Database
DATABASE_URL=postgresql+psycopg://sportshub:sportshub@localhost:5432/sportshub
TEST_DATABASE_URL=postgresql+psycopg://sportshub:sportshub@localhost:5432/sportshub_test

# JWT
JWT_SECRET_KEY=change-me-too-32-chars-minimum-please
JWT_ACCESS_TOKEN_MINUTES=15
JWT_REFRESH_TOKEN_DAYS=7

# CORS (comma-separated)
CORS_ORIGINS=http://localhost:4200

# Rate limiting
RATE_LIMIT_LOGIN=5/minute
RATE_LIMIT_REGISTER=3/minute
RATE_LIMIT_DEFAULT=100/minute

# Matchmaking weights (must sum to 1.0)
MATCH_WEIGHT_SKILL=0.5
MATCH_WEIGHT_DISTANCE=0.3
MATCH_WEIGHT_SCHEDULE=0.2

# Logging
LOG_LEVEL=INFO
```

- [ ] **Step 5: Create `wsgi.py`**

```python
from app import create_app

app = create_app()
```

- [ ] **Step 6: Create empty `app/__init__.py`, `tests/__init__.py`, `tests/conftest.py`**

`app/__init__.py`:
```python
# Filled in Task 0.4
```

`tests/__init__.py`: (empty file)

`tests/conftest.py`:
```python
# Filled in Task 0.5
```

- [ ] **Step 7: Verify dependency install**

Run:
```bash
python -m venv .venv
.venv\Scripts\activate     # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Expected: all packages install without conflicts.

- [ ] **Step 8: Commit**

Suggested message: `chore: scaffold project structure and dependencies`. **Wait for user.**

---

### Task 0.2: Config classes

**Files:**
- Create: `app/config.py`

- [ ] **Step 1: Write the failing test**

Create `tests/unit/test_config.py`:
```python
import os
import pytest
from app.config import DevConfig, TestConfig, ProdConfig, get_config


def test_dev_config_loads_database_url(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://x:y@h/db")
    monkeypatch.setenv("SECRET_KEY", "dev-secret-key-padding-padding-32")
    monkeypatch.setenv("JWT_SECRET_KEY", "jwt-secret-key-padding-padding-32")
    cfg = DevConfig()
    assert cfg.SQLALCHEMY_DATABASE_URI == "postgresql+psycopg://x:y@h/db"
    assert cfg.DEBUG is True


def test_prod_config_rejects_weak_secret(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "short")
    monkeypatch.setenv("JWT_SECRET_KEY", "short")
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://x:y@h/db")
    with pytest.raises(ValueError, match="SECRET_KEY"):
        ProdConfig()


def test_get_config_picks_by_env(monkeypatch):
    monkeypatch.setenv("FLASK_ENV", "testing")
    assert get_config() is TestConfig
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/unit/test_config.py -v
```
Expected: FAIL with `ModuleNotFoundError: No module named 'app.config'`.

- [ ] **Step 3: Implement `app/config.py`**

```python
import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class _Base:
    APP_NAME = os.getenv("APP_NAME", "SportsHub")
    SECRET_KEY = os.getenv("SECRET_KEY", "")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.getenv("JWT_ACCESS_TOKEN_MINUTES", "15"))
    )
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(
        days=int(os.getenv("JWT_REFRESH_TOKEN_DAYS", "7"))
    )

    CORS_ORIGINS = [
        o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()
    ]

    RATE_LIMIT_LOGIN = os.getenv("RATE_LIMIT_LOGIN", "5/minute")
    RATE_LIMIT_REGISTER = os.getenv("RATE_LIMIT_REGISTER", "3/minute")
    RATE_LIMIT_DEFAULT = os.getenv("RATE_LIMIT_DEFAULT", "100/minute")

    MATCH_WEIGHT_SKILL = float(os.getenv("MATCH_WEIGHT_SKILL", "0.5"))
    MATCH_WEIGHT_DISTANCE = float(os.getenv("MATCH_WEIGHT_DISTANCE", "0.3"))
    MATCH_WEIGHT_SCHEDULE = float(os.getenv("MATCH_WEIGHT_SCHEDULE", "0.2"))

    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # APIFlask
    SPEC_FORMAT = "json"
    DOCS_FAVICON = None
    AUTO_TAGS = True

    def __init__(self):
        self._validate()

    def _validate(self):
        if len(self.SECRET_KEY) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters")
        if len(self.JWT_SECRET_KEY) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters")
        if not self.SQLALCHEMY_DATABASE_URI:
            raise ValueError("DATABASE_URL is required")


class DevConfig(_Base):
    DEBUG = True
    TESTING = False


class TestConfig(_Base):
    DEBUG = False
    TESTING = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "TEST_DATABASE_URL", "sqlite:///:memory:"
    )

    def _validate(self):
        # tests use shorter secrets / sqlite — relax
        pass


class ProdConfig(_Base):
    DEBUG = False
    TESTING = False
    # _validate inherited — strict


def get_config():
    env = os.getenv("FLASK_ENV", "development").lower()
    return {
        "development": DevConfig,
        "testing": TestConfig,
        "production": ProdConfig,
    }.get(env, DevConfig)
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/unit/test_config.py -v
```
Expected: 3 passed.

- [ ] **Step 5: Commit**

Suggested: `feat(config): environment-driven config classes with validation`. **Wait for user.**

---

### Task 0.3: Extensions singleton

**Files:**
- Create: `app/extensions.py`

- [ ] **Step 1: Implement (no test — pure wiring)**

```python
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_cors import CORS

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
limiter = Limiter(key_func=get_remote_address)
cors = CORS()
```

- [ ] **Step 2: Commit**

Suggested: `feat(extensions): singleton init for db, migrate, jwt, limiter, cors`. **Wait for user.**

---

### Task 0.4: Centralized error handling + envelope

**Files:**
- Create: `app/core/__init__.py` (empty)
- Create: `app/core/errors.py`
- Create: `tests/unit/test_errors.py`

- [ ] **Step 1: Write the failing test**

`tests/unit/test_errors.py`:
```python
import pytest
from flask import Flask
from app.core.errors import (
    AppError,
    NotFoundError,
    ConflictError,
    ForbiddenError,
    ValidationError,
    register_error_handlers,
)


@pytest.fixture
def app():
    app = Flask(__name__)
    register_error_handlers(app)

    @app.route("/raise/<kind>")
    def raise_kind(kind):
        match kind:
            case "notfound":
                raise NotFoundError("widget not found")
            case "conflict":
                raise ConflictError("already exists", details={"field": "email"})
            case "forbidden":
                raise ForbiddenError("nope")
            case "validation":
                raise ValidationError("bad input", details={"x": ["required"]})
            case "boom":
                raise RuntimeError("kaboom")
        return ""

    return app


def test_envelope_for_app_error(app):
    client = app.test_client()
    r = client.get("/raise/notfound")
    assert r.status_code == 404
    body = r.get_json()
    assert body["error"]["code"] == "NOT_FOUND"
    assert body["error"]["message"] == "widget not found"


def test_envelope_for_validation(app):
    r = app.test_client().get("/raise/validation")
    assert r.status_code == 422
    assert r.get_json()["error"]["details"] == {"x": ["required"]}


def test_envelope_for_unhandled(app):
    r = app.test_client().get("/raise/boom")
    assert r.status_code == 500
    assert r.get_json()["error"]["code"] == "INTERNAL_ERROR"
```

- [ ] **Step 2: Run test — expect ImportError**

```bash
pytest tests/unit/test_errors.py -v
```
Expected: FAIL on import.

- [ ] **Step 3: Implement `app/core/errors.py`**

```python
import logging
from flask import jsonify
from werkzeug.exceptions import HTTPException

log = logging.getLogger(__name__)


class AppError(Exception):
    code = "APP_ERROR"
    status = 500

    def __init__(self, message: str, *, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class NotFoundError(AppError):
    code = "NOT_FOUND"
    status = 404


class ConflictError(AppError):
    code = "CONFLICT"
    status = 409


class ForbiddenError(AppError):
    code = "FORBIDDEN"
    status = 403


class UnauthorizedError(AppError):
    code = "UNAUTHORIZED"
    status = 401


class ValidationError(AppError):
    code = "VALIDATION_ERROR"
    status = 422


def _envelope(code: str, message: str, details: dict | None = None, status: int = 500):
    return jsonify({"error": {"code": code, "message": message, "details": details or {}}}), status


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def _app_error(e: AppError):
        return _envelope(e.code, e.message, e.details, e.status)

    @app.errorhandler(HTTPException)
    def _http(e: HTTPException):
        return _envelope(
            code=e.name.upper().replace(" ", "_"),
            message=e.description or e.name,
            status=e.code or 500,
        )

    @app.errorhandler(Exception)
    def _unhandled(e: Exception):
        log.exception("Unhandled exception")
        return _envelope("INTERNAL_ERROR", "An unexpected error occurred", status=500)
```

- [ ] **Step 4: Run test to verify pass**

Expected: 3 passed.

- [ ] **Step 5: Commit**

Suggested: `feat(core): centralized error envelope with typed exceptions`. **Wait for user.**

---

### Task 0.5: Mixins (Timestamp + SoftDelete) and base model

**Files:**
- Create: `app/models/__init__.py` (empty)
- Create: `app/models/_base.py`

- [ ] **Step 1: Write the failing test**

`tests/unit/test_mixins.py`:
```python
from datetime import datetime, timedelta
from sqlalchemy import Column, Integer, create_engine
from sqlalchemy.orm import sessionmaker
from app.extensions import db
from app.models._base import TimestampMixin, SoftDeleteMixin


def test_softdelete_sets_deleted_at():
    class M(SoftDeleteMixin):
        pass

    m = M()
    assert m.deleted_at is None
    m.soft_delete()
    assert m.deleted_at is not None
    assert m.is_deleted is True
```

- [ ] **Step 2: Implement `app/models/_base.py`**

```python
from datetime import datetime, UTC
from sqlalchemy import Column, DateTime
from sqlalchemy.orm import declared_attr


def _utcnow():
    return datetime.now(UTC)


class TimestampMixin:
    @declared_attr
    def created_at(cls):
        return Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    @declared_attr
    def updated_at(cls):
        return Column(
            DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow
        )


class SoftDeleteMixin:
    deleted_at = Column(DateTime(timezone=True), nullable=True, default=None)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None

    def soft_delete(self):
        self.deleted_at = _utcnow()
```

- [ ] **Step 3: Run test → pass. Commit.**

Suggested: `feat(models): timestamp + soft-delete mixins`. **Wait for user.**

---

### Task 0.6: Pagination helper

**Files:**
- Create: `app/core/pagination.py`
- Create: `tests/unit/test_pagination.py`

- [ ] **Step 1: Test**

```python
from app.core.pagination import paginate_response


def test_paginate_shape():
    items = [{"id": i} for i in range(1, 21)]
    out = paginate_response(items=items, page=2, per_page=20, total=137)
    assert out == {
        "items": items,
        "page": 2,
        "per_page": 20,
        "total": 137,
        "pages": 7,
    }
```

- [ ] **Step 2: Implement**

```python
import math


def paginate_response(*, items, page: int, per_page: int, total: int) -> dict:
    pages = math.ceil(total / per_page) if per_page else 0
    return {
        "items": items,
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }


def parse_page_args(args, default_per_page: int = 20, max_per_page: int = 100):
    page = max(1, int(args.get("page", 1)))
    per_page = min(max_per_page, max(1, int(args.get("per_page", default_per_page))))
    return page, per_page
```

- [ ] **Step 3: Test → pass. Commit.**

Suggested: `feat(core): pagination helper with Angular-friendly shape`. **Wait for user.**

---

### Task 0.7: Structured logging + request id

**Files:**
- Create: `app/core/logging.py`

- [ ] **Step 1: Implement (no unit test — wired in app factory and tested via integration in Phase 2)**

```python
import logging
import time
import uuid
from flask import g, request
from pythonjsonlogger import jsonlogger


def setup_logging(app):
    handler = logging.StreamHandler()
    fmt = jsonlogger.JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s"
    )
    handler.setFormatter(fmt)

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(app.config.get("LOG_LEVEL", "INFO"))

    @app.before_request
    def _start():
        g.request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
        g.start_time = time.perf_counter()

    @app.after_request
    def _log(resp):
        duration_ms = (time.perf_counter() - g.start_time) * 1000
        logging.getLogger("request").info(
            "request",
            extra={
                "request_id": g.request_id,
                "method": request.method,
                "path": request.path,
                "status": resp.status_code,
                "duration_ms": round(duration_ms, 2),
            },
        )
        resp.headers["X-Request-ID"] = g.request_id
        return resp
```

- [ ] **Step 2: Commit.**

Suggested: `feat(core): structured JSON request logging with request id`. **Wait for user.**

---

### Task 0.8: Security helpers (password + decorators)

**Files:**
- Create: `app/core/security.py`
- Create: `tests/unit/test_security.py`

- [ ] **Step 1: Test**

```python
from app.core.security import hash_password, verify_password


def test_hash_then_verify():
    h = hash_password("hunter22-strong-password")
    assert verify_password("hunter22-strong-password", h)
    assert not verify_password("wrong", h)


def test_hash_is_argon2id():
    h = hash_password("any-password-1234")
    assert h.startswith("$argon2id$")
```

- [ ] **Step 2: Implement**

```python
from functools import wraps
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from flask_jwt_extended import get_jwt
from app.core.errors import ForbiddenError, NotFoundError

_ph = PasswordHasher()


def hash_password(plain: str) -> str:
    return _ph.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return _ph.verify(hashed, plain)
    except VerifyMismatchError:
        return False


def require_roles(*roles: str):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            claims = get_jwt()
            user_roles = set(claims.get("roles", []))
            if not user_roles.intersection(roles):
                raise ForbiddenError("Insufficient role")
            return fn(*args, **kwargs)
        return wrapper
    return deco


def require_owner(loader, *, owner_field: str = "user_id"):
    """`loader(**kwargs) -> model_or_none`. Compares model.owner_field to current user."""
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            from flask_jwt_extended import get_jwt_identity
            obj = loader(**kwargs)
            if obj is None:
                raise NotFoundError("Resource not found")
            user_id = get_jwt_identity()
            if str(getattr(obj, owner_field)) != str(user_id):
                raise ForbiddenError("Not the owner")
            return fn(*args, **kwargs)
        return wrapper
    return deco
```

- [ ] **Step 3: Test → pass. Commit.**

Suggested: `feat(security): argon2 hashing + role/owner decorators`. **Wait for user.**

---

### Task 0.9: App factory wiring

**Files:**
- Modify: `app/__init__.py`

- [ ] **Step 1: Implement**

```python
from apiflask import APIFlask
from app.config import get_config
from app.extensions import db, migrate, jwt, limiter, cors
from app.core.errors import register_error_handlers
from app.core.logging import setup_logging


def create_app(config_class=None):
    app = APIFlask(
        __name__,
        title="SportsHub API",
        version="1.0.0",
        docs_path="/docs",
        spec_path="/openapi.json",
    )

    cfg = config_class or get_config()
    app.config.from_object(cfg() if isinstance(cfg, type) else cfg)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    limiter.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    setup_logging(app)
    register_error_handlers(app)

    _register_blueprints(app)
    _register_jwt_callbacks(app)

    return app


def _register_blueprints(app):
    # filled in as modules are added
    from app.auth.routes import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")


def _register_jwt_callbacks(app):
    from app.auth.jwt_callbacks import register
    register(jwt)
```

- [ ] **Step 2: Note — this won't fully boot until Phase 2 (auth blueprint) exists. That's expected.**

- [ ] **Step 3: Commit.**

Suggested: `feat(app): APIFlask factory with extensions, errors, logging`. **Wait for user.**

---

### Task 0.10: Test fixtures

**Files:**
- Modify: `tests/conftest.py`

- [ ] **Step 1: Implement**

```python
import os
import pytest

os.environ.setdefault("FLASK_ENV", "testing")
os.environ.setdefault("SECRET_KEY", "test-secret-key-padding-padding-32")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret-padding-padding-32")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("TEST_DATABASE_URL", "sqlite:///:memory:")


@pytest.fixture(scope="session")
def app():
    from app import create_app
    from app.config import TestConfig
    app = create_app(TestConfig)
    with app.app_context():
        from app.extensions import db
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def db_session(app):
    from app.extensions import db
    yield db.session
    db.session.rollback()
```

- [ ] **Step 2: Commit.**

Suggested: `test: shared fixtures for app, client, db session`. **Wait for user.**

---

## Phase 1 — Database Core: Users, Roles, Initial Migration

### Task 1.1: Role + User models

**Files:**
- Create: `app/models/role.py`
- Create: `app/models/user.py`
- Create: `tests/unit/test_user_model.py`

- [ ] **Step 1: Write tests**

`tests/unit/test_user_model.py`:
```python
import uuid
from app.models.user import User
from app.models.role import Role


def test_user_id_is_uuid():
    u = User(email="a@b.com", password_hash="x", full_name="A")
    assert isinstance(u.id, uuid.UUID) or u.id is None  # filled at flush


def test_user_has_role(db_session):
    role = Role(name="admin", description="d")
    user = User(email="x@y.z", password_hash="h", full_name="X")
    user.roles.append(role)
    db_session.add(user)
    db_session.flush()
    assert "admin" in [r.name for r in user.roles]
```

- [ ] **Step 2: Implement `app/models/role.py`**

```python
from sqlalchemy import Column, Integer, String, Table, ForeignKey
from app.extensions import db


user_roles = Table(
    "user_roles",
    db.metadata,
    Column("user_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
)


class Role(db.Model):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True)
    name = Column(String(64), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
```

- [ ] **Step 3: Implement `app/models/user.py`**

```python
import uuid
from sqlalchemy import Column, String, Boolean, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.extensions import db
from app.models._base import TimestampMixin, SoftDeleteMixin
from app.models.role import user_roles, Role


class User(db.Model, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(32), nullable=True)
    avatar_url = Column(String(512), nullable=True)
    skill_level = Column(Float, nullable=True, default=1.0)  # 1.0 .. 5.0
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)

    roles = relationship("Role", secondary=user_roles, lazy="joined")
```

- [ ] **Step 4: Run tests → pass.**

Note: SQLite doesn't support `UUID` natively. SQLAlchemy emulates via CHAR(32). Tests pass; Postgres uses native UUID in prod.

- [ ] **Step 5: Commit.**

Suggested: `feat(models): User and Role with many-to-many and soft delete`. **Wait for user.**

---

### Task 1.2: Refresh tokens + token blocklist models

**Files:**
- Create: `app/models/token.py`

- [ ] **Step 1: Implement**

```python
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, BigInteger
from sqlalchemy.dialects.postgresql import UUID
from app.extensions import db
from app.models._base import TimestampMixin


class RefreshToken(db.Model, TimestampMixin):
    __tablename__ = "refresh_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash = Column(String(255), nullable=False, unique=True)
    device_info = Column(String(255), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked_at = Column(DateTime(timezone=True), nullable=True)


class TokenBlocklist(db.Model):
    __tablename__ = "token_blocklist"
    jti = Column(String(36), primary_key=True)
    expires_at = Column(DateTime(timezone=True), nullable=False, index=True)
```

- [ ] **Step 2: Commit.**

Suggested: `feat(models): refresh tokens and JWT blocklist tables`. **Wait for user.**

---

### Task 1.3: Initial Alembic migration (with `btree_gist`)

**Files:**
- Create: `migrations/` (via `flask db init`)
- Create: `migrations/versions/<rev>_initial.py`

- [ ] **Step 1: Init migrations**

```bash
flask --app wsgi db init
```

- [ ] **Step 2: Generate migration**

```bash
flask --app wsgi db migrate -m "initial: users, roles, tokens"
```

- [ ] **Step 3: Edit the generated migration to enable `btree_gist`**

In the generated `migrations/versions/<rev>_initial_*.py`, prepend to `upgrade()`:

```python
def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
    # ... rest of generated ops
```

And to `downgrade()`:

```python
def downgrade():
    # ... generated drops
    op.execute("DROP EXTENSION IF EXISTS btree_gist")
```

- [ ] **Step 4: Apply against a running Postgres (Phase 0 Docker not yet done — start one ad-hoc)**

```bash
docker run -d --name pg-tmp -e POSTGRES_USER=sportshub -e POSTGRES_PASSWORD=sportshub -e POSTGRES_DB=sportshub -p 5432:5432 postgres:16
flask --app wsgi db upgrade
```
Expected: migration applies cleanly. Tear down with `docker rm -f pg-tmp` when done verifying.

- [ ] **Step 5: Commit.**

Suggested: `chore(db): initial migration with btree_gist extension`. **Wait for user.**

---

### Task 1.4: Seed roles + sports

**Files:**
- Create: `app/seeds/__init__.py` (empty)
- Create: `app/seeds/seed.py`

(Sports model defined here too — small enough to bundle.)

- [ ] **Step 1: Add Sport model**

Create `app/models/sport.py`:
```python
from sqlalchemy import Column, Integer, String
from app.extensions import db


class Sport(db.Model):
    __tablename__ = "sports"
    id = Column(Integer, primary_key=True)
    name = Column(String(64), unique=True, nullable=False)
    icon_url = Column(String(512), nullable=True)
    default_team_size = Column(Integer, nullable=False, default=11)
```

- [ ] **Step 2: Generate + apply migration**

```bash
flask --app wsgi db migrate -m "add sports"
flask --app wsgi db upgrade
```

- [ ] **Step 3: Implement `app/seeds/seed.py`**

```python
from app.extensions import db
from app.models.role import Role
from app.models.sport import Sport
from app.models.user import User
from app.core.security import hash_password


ROLES = [
    ("user", "Standard user"),
    ("team_captain", "Captains a team"),
    ("venue_owner", "Owns a venue"),
    ("admin", "Administrator"),
]

SPORTS = [
    ("Football", 11),
    ("Basketball", 5),
    ("Tennis", 2),
    ("Volleyball", 6),
    ("Padel", 4),
]


def run():
    _seed_roles()
    _seed_sports()
    _seed_admin()
    db.session.commit()


def _seed_roles():
    for name, desc in ROLES:
        if not db.session.query(Role).filter_by(name=name).first():
            db.session.add(Role(name=name, description=desc))


def _seed_sports():
    for name, size in SPORTS:
        if not db.session.query(Sport).filter_by(name=name).first():
            db.session.add(Sport(name=name, default_team_size=size))


def _seed_admin():
    if db.session.query(User).filter_by(email="admin@sportshub.local").first():
        return
    admin = User(
        email="admin@sportshub.local",
        password_hash=hash_password("Admin1234!"),
        full_name="Admin",
        is_active=True,
    )
    db.session.flush()
    admin_role = db.session.query(Role).filter_by(name="admin").first()
    if admin_role:
        admin.roles.append(admin_role)
    db.session.add(admin)
```

- [ ] **Step 4: Register CLI command**

In `app/__init__.py`, add inside `create_app`:
```python
@app.cli.command("seed")
def _seed_cmd():
    from app.seeds.seed import run
    run()
    print("Seed complete.")
```

- [ ] **Step 5: Run + verify**

```bash
flask --app wsgi seed
```
Expected: "Seed complete." Roles, sports, and admin user populated.

- [ ] **Step 6: Commit.**

Suggested: `feat(seeds): roles, sports, default admin`. **Wait for user.**

---

## Phase 2 — Auth (Full TDD)

### Task 2.1: Auth schemas

**Files:**
- Create: `app/auth/__init__.py` (empty)
- Create: `app/auth/schemas.py`

- [ ] **Step 1: Implement**

```python
from apiflask import Schema
from apiflask.fields import String, Email, List
from apiflask.validators import Length, Regexp


class RegisterSchema(Schema):
    email = Email(required=True)
    password = String(required=True, validate=Length(min=8, max=128))
    full_name = String(required=True, validate=Length(min=2, max=255))
    phone = String(load_default=None, validate=Length(max=32))


class LoginSchema(Schema):
    email = Email(required=True)
    password = String(required=True, validate=Length(min=1))


class TokenPairSchema(Schema):
    access_token = String()
    refresh_token = String()


class RefreshSchema(Schema):
    refresh_token = String(required=True)


class UserPublicSchema(Schema):
    id = String()
    email = Email()
    full_name = String()
    phone = String()
    avatar_url = String()
    skill_level = String()
    roles = List(String())
```

- [ ] **Step 2: Commit.**

Suggested: `feat(auth): request/response schemas`. **Wait for user.**

---

### Task 2.2: Auth repository

**Files:**
- Create: `app/auth/repository.py`

- [ ] **Step 1: Implement**

```python
import hashlib
from datetime import datetime, UTC
from app.extensions import db
from app.models.user import User
from app.models.token import RefreshToken, TokenBlocklist


def get_user_by_email(email: str) -> User | None:
    return db.session.query(User).filter(User.email == email.lower(), User.deleted_at.is_(None)).first()


def get_user_by_id(user_id) -> User | None:
    return db.session.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()


def add_user(user: User):
    db.session.add(user)


def hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


def store_refresh_token(*, user_id, raw_token: str, expires_at, device_info: str | None):
    rt = RefreshToken(
        user_id=user_id,
        token_hash=hash_token(raw_token),
        expires_at=expires_at,
        device_info=device_info,
    )
    db.session.add(rt)
    return rt


def get_active_refresh_token(raw_token: str) -> RefreshToken | None:
    h = hash_token(raw_token)
    return (
        db.session.query(RefreshToken)
        .filter(
            RefreshToken.token_hash == h,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > datetime.now(UTC),
        )
        .first()
    )


def revoke_refresh_token(rt: RefreshToken):
    rt.revoked_at = datetime.now(UTC)


def revoke_all_user_refresh_tokens(user_id):
    now = datetime.now(UTC)
    db.session.query(RefreshToken).filter(
        RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None)
    ).update({"revoked_at": now})


def blocklist_jti(jti: str, expires_at):
    db.session.add(TokenBlocklist(jti=jti, expires_at=expires_at))


def is_jti_blocklisted(jti: str) -> bool:
    return db.session.query(TokenBlocklist).filter_by(jti=jti).first() is not None
```

- [ ] **Step 2: Commit.**

Suggested: `feat(auth): repository for users + tokens`. **Wait for user.**

---

### Task 2.3: Auth service

**Files:**
- Create: `app/auth/service.py`
- Create: `tests/unit/test_auth_service.py`

- [ ] **Step 1: Tests**

```python
import pytest
from app.auth import service
from app.core.errors import ConflictError, UnauthorizedError


def test_register_creates_user(app, db_session):
    with app.app_context():
        out = service.register(
            email="new@x.io", password="StrongPass1!", full_name="New", phone=None
        )
        assert out.email == "new@x.io"


def test_register_rejects_duplicate(app):
    with app.app_context():
        service.register(email="dup@x.io", password="StrongPass1!", full_name="A", phone=None)
        with pytest.raises(ConflictError):
            service.register(email="dup@x.io", password="StrongPass1!", full_name="A", phone=None)


def test_login_wrong_password_raises(app):
    with app.app_context():
        service.register(email="lp@x.io", password="StrongPass1!", full_name="L", phone=None)
        with pytest.raises(UnauthorizedError):
            service.authenticate(email="lp@x.io", password="WRONG")
```

- [ ] **Step 2: Implement**

```python
import secrets
from datetime import datetime, UTC
from flask import current_app
from flask_jwt_extended import create_access_token, create_refresh_token, decode_token
from app.extensions import db
from app.models.user import User
from app.models.role import Role
from app.core.security import hash_password, verify_password
from app.core.errors import ConflictError, UnauthorizedError, NotFoundError
from app.auth import repository as repo


def register(*, email: str, password: str, full_name: str, phone: str | None) -> User:
    email = email.lower().strip()
    if repo.get_user_by_email(email):
        raise ConflictError("Email already registered", details={"email": "taken"})
    user = User(
        email=email,
        password_hash=hash_password(password),
        full_name=full_name,
        phone=phone,
        is_active=True,
    )
    default_role = db.session.query(Role).filter_by(name="user").first()
    if default_role:
        user.roles.append(default_role)
    repo.add_user(user)
    db.session.commit()
    return user


def authenticate(*, email: str, password: str) -> User:
    user = repo.get_user_by_email(email.lower().strip())
    if not user or not user.is_active:
        raise UnauthorizedError("Invalid credentials")
    if not verify_password(password, user.password_hash):
        raise UnauthorizedError("Invalid credentials")
    return user


def issue_token_pair(user: User, *, device_info: str | None = None) -> dict:
    additional_claims = {"roles": [r.name for r in user.roles]}
    access = create_access_token(identity=str(user.id), additional_claims=additional_claims)
    raw_refresh = secrets.token_urlsafe(64)
    refresh = create_refresh_token(identity=str(user.id), additional_claims={"rt": raw_refresh})

    expires = datetime.now(UTC) + current_app.config["JWT_REFRESH_TOKEN_EXPIRES"]
    repo.store_refresh_token(
        user_id=user.id,
        raw_token=raw_refresh,
        expires_at=expires,
        device_info=device_info,
    )
    db.session.commit()
    return {"access_token": access, "refresh_token": refresh}


def rotate_refresh(*, refresh_jwt: str) -> dict:
    decoded = decode_token(refresh_jwt)
    raw = decoded.get("rt")
    if not raw:
        raise UnauthorizedError("Invalid refresh token")
    rt = repo.get_active_refresh_token(raw)
    if not rt:
        raise UnauthorizedError("Refresh token revoked or expired")
    repo.revoke_refresh_token(rt)
    user = repo.get_user_by_id(rt.user_id)
    if not user:
        raise UnauthorizedError("User not found")
    return issue_token_pair(user)


def logout(*, refresh_jwt: str | None, access_jti: str | None, access_exp):
    if refresh_jwt:
        try:
            raw = decode_token(refresh_jwt).get("rt")
            rt = repo.get_active_refresh_token(raw) if raw else None
            if rt:
                repo.revoke_refresh_token(rt)
        except Exception:
            pass
    if access_jti and access_exp:
        repo.blocklist_jti(access_jti, datetime.fromtimestamp(access_exp, tz=UTC))
    db.session.commit()
```

- [ ] **Step 3: Tests → pass. Commit.**

Suggested: `feat(auth): service layer for register/login/refresh/logout`. **Wait for user.**

---

### Task 2.4: JWT callbacks

**Files:**
- Create: `app/auth/jwt_callbacks.py`

- [ ] **Step 1: Implement**

```python
from app.auth.repository import is_jti_blocklisted


def register(jwt):
    @jwt.token_in_blocklist_loader
    def check_blocklist(jwt_header, jwt_payload):
        return is_jti_blocklisted(jwt_payload["jti"])
```

- [ ] **Step 2: Commit.**

Suggested: `feat(auth): JWT blocklist callback`. **Wait for user.**

---

### Task 2.5: Auth routes (with rate limiting + integration tests)

**Files:**
- Create: `app/auth/routes.py`
- Create: `tests/integration/test_auth_flow.py`

- [ ] **Step 1: Tests (integration)**

```python
def test_register_then_login(client):
    r = client.post("/api/v1/auth/register", json={
        "email": "flow@x.io", "password": "StrongPass1!", "full_name": "Flow"
    })
    assert r.status_code == 201

    r2 = client.post("/api/v1/auth/login", json={
        "email": "flow@x.io", "password": "StrongPass1!"
    })
    assert r2.status_code == 200
    body = r2.get_json()
    assert "access_token" in body and "refresh_token" in body


def test_me_requires_auth(client):
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401


def test_me_with_token(client):
    client.post("/api/v1/auth/register", json={
        "email": "me@x.io", "password": "StrongPass1!", "full_name": "Me"
    })
    tokens = client.post("/api/v1/auth/login", json={
        "email": "me@x.io", "password": "StrongPass1!"
    }).get_json()
    r = client.get("/api/v1/auth/me", headers={
        "Authorization": f"Bearer {tokens['access_token']}"
    })
    assert r.status_code == 200
    assert r.get_json()["email"] == "me@x.io"


def test_refresh_rotates_token(client):
    client.post("/api/v1/auth/register", json={
        "email": "rot@x.io", "password": "StrongPass1!", "full_name": "Rot"
    })
    tokens = client.post("/api/v1/auth/login", json={
        "email": "rot@x.io", "password": "StrongPass1!"
    }).get_json()

    r = client.post("/api/v1/auth/refresh", headers={
        "Authorization": f"Bearer {tokens['refresh_token']}"
    })
    assert r.status_code == 200
    new_tokens = r.get_json()
    assert new_tokens["access_token"] != tokens["access_token"]

    # old refresh should now fail
    r2 = client.post("/api/v1/auth/refresh", headers={
        "Authorization": f"Bearer {tokens['refresh_token']}"
    })
    assert r2.status_code == 401
```

- [ ] **Step 2: Implement**

```python
from apiflask import APIBlueprint
from flask import current_app, request
from flask_jwt_extended import (
    jwt_required, get_jwt_identity, get_jwt
)
from app.extensions import limiter
from app.auth.schemas import (
    RegisterSchema, LoginSchema, TokenPairSchema, UserPublicSchema
)
from app.auth import service
from app.auth.repository import get_user_by_id

bp = APIBlueprint("auth", __name__)


@bp.post("/register")
@bp.input(RegisterSchema)
@bp.output(UserPublicSchema, status_code=201)
@bp.doc(summary="Register a new user")
def register(json_data):
    limiter.limit(current_app.config["RATE_LIMIT_REGISTER"])(lambda: None)()
    user = service.register(**json_data)
    return _user_public(user)


@bp.post("/login")
@bp.input(LoginSchema)
@bp.output(TokenPairSchema)
@bp.doc(summary="Login with email and password")
def login(json_data):
    limiter.limit(current_app.config["RATE_LIMIT_LOGIN"])(lambda: None)()
    user = service.authenticate(**json_data)
    return service.issue_token_pair(user, device_info=request.headers.get("User-Agent"))


@bp.post("/refresh")
@bp.output(TokenPairSchema)
@jwt_required(refresh=True)
@bp.doc(summary="Exchange refresh for a new token pair")
def refresh():
    auth_header = request.headers.get("Authorization", "")
    refresh_jwt = auth_header.removeprefix("Bearer ").strip()
    return service.rotate_refresh(refresh_jwt=refresh_jwt)


@bp.post("/logout")
@jwt_required()
@bp.doc(summary="Logout — revoke refresh token + blocklist current access")
def logout():
    claims = get_jwt()
    body = request.get_json(silent=True) or {}
    service.logout(
        refresh_jwt=body.get("refresh_token"),
        access_jti=claims.get("jti"),
        access_exp=claims.get("exp"),
    )
    return {"ok": True}, 204


@bp.get("/me")
@bp.output(UserPublicSchema)
@jwt_required()
@bp.doc(summary="Get the authenticated user")
def me():
    user = get_user_by_id(get_jwt_identity())
    return _user_public(user)


def _user_public(user):
    return {
        "id": str(user.id),
        "email": user.email,
        "full_name": user.full_name,
        "phone": user.phone,
        "avatar_url": user.avatar_url,
        "skill_level": str(user.skill_level) if user.skill_level is not None else None,
        "roles": [r.name for r in user.roles],
    }
```

> **Note on the `limiter.limit(...)` pattern above:** APIFlask Blueprint route decorators don't compose cleanly with Flask-Limiter's decorator-style API. The runtime call inside the handler does the same job. If executor prefers `@limiter.limit(...)`, swap to using a plain Flask Blueprint for auth — both work; the inline call is simpler.

- [ ] **Step 3: Tests → pass. Commit.**

Suggested: `feat(auth): register/login/refresh/logout/me endpoints with rate limit`. **Wait for user.**

---

## Phase 3 — Users Module (Full TDD — Pattern Reference)

### Task 3.1: User schemas + repo + service

**Files:**
- Create: `app/api/__init__.py`, `app/api/v1/__init__.py`, `app/api/v1/users/__init__.py` (all empty)
- Create: `app/api/v1/users/schemas.py`
- Create: `app/api/v1/users/repository.py`
- Create: `app/api/v1/users/service.py`

- [ ] **Step 1: Schemas**

`app/api/v1/users/schemas.py`:
```python
from apiflask import Schema
from apiflask.fields import String, Email, Float, Integer, List, Nested
from apiflask.validators import Length, Range


class UserUpdateSchema(Schema):
    full_name = String(validate=Length(min=2, max=255))
    phone = String(validate=Length(max=32))
    avatar_url = String(validate=Length(max=512))
    skill_level = Float(validate=Range(min=1.0, max=5.0))
    lat = Float()
    lng = Float()


class ChangePasswordSchema(Schema):
    current_password = String(required=True, validate=Length(min=1))
    new_password = String(required=True, validate=Length(min=8, max=128))


class UserPublicSchema(Schema):
    id = String()
    email = Email()
    full_name = String()
    phone = String()
    avatar_url = String()
    skill_level = Float()
    roles = List(String())


class UserListQuerySchema(Schema):
    page = Integer(load_default=1)
    per_page = Integer(load_default=20, validate=Range(min=1, max=100))
    search = String(load_default=None)


class UserPageSchema(Schema):
    items = List(Nested(UserPublicSchema))
    page = Integer()
    per_page = Integer()
    total = Integer()
    pages = Integer()
```

- [ ] **Step 2: Repository**

`app/api/v1/users/repository.py`:
```python
from sqlalchemy import or_, func
from app.extensions import db
from app.models.user import User


def list_users(*, page: int, per_page: int, search: str | None):
    q = db.session.query(User).filter(User.deleted_at.is_(None))
    if search:
        like = f"%{search.lower()}%"
        q = q.filter(or_(func.lower(User.email).like(like), func.lower(User.full_name).like(like)))
    total = q.count()
    items = q.order_by(User.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return items, total


def get_user(user_id) -> User | None:
    return db.session.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()
```

- [ ] **Step 3: Service**

`app/api/v1/users/service.py`:
```python
from app.extensions import db
from app.api.v1.users import repository as repo
from app.core.errors import NotFoundError, UnauthorizedError
from app.core.security import hash_password, verify_password


def update_profile(user_id, data: dict):
    user = repo.get_user(user_id)
    if not user:
        raise NotFoundError("User not found")
    for k, v in data.items():
        setattr(user, k, v)
    db.session.commit()
    return user


def change_password(user_id, current_password: str, new_password: str):
    user = repo.get_user(user_id)
    if not user:
        raise NotFoundError("User not found")
    if not verify_password(current_password, user.password_hash):
        raise UnauthorizedError("Current password is incorrect")
    user.password_hash = hash_password(new_password)
    db.session.commit()


def soft_delete(user_id):
    user = repo.get_user(user_id)
    if not user:
        raise NotFoundError("User not found")
    user.soft_delete()
    user.is_active = False
    db.session.commit()
```

- [ ] **Step 4: Commit.**

Suggested: `feat(users): schemas, repo, service`. **Wait for user.**

---

### Task 3.2: User routes + integration test

**Files:**
- Create: `app/api/v1/users/routes.py`
- Create: `tests/integration/test_users.py`
- Modify: `app/__init__.py` to register the blueprint

- [ ] **Step 1: Tests**

```python
def _auth(client, email="u@x.io"):
    client.post("/api/v1/auth/register", json={
        "email": email, "password": "StrongPass1!", "full_name": "U"
    })
    t = client.post("/api/v1/auth/login", json={
        "email": email, "password": "StrongPass1!"
    }).get_json()
    return {"Authorization": f"Bearer {t['access_token']}"}


def test_list_users_paginated(client):
    h = _auth(client)
    r = client.get("/api/v1/users?page=1&per_page=10", headers=h)
    assert r.status_code == 200
    body = r.get_json()
    assert {"items", "page", "per_page", "total", "pages"} <= set(body)


def test_update_own_profile(client):
    h = _auth(client, "own@x.io")
    me = client.get("/api/v1/auth/me", headers=h).get_json()
    r = client.patch(f"/api/v1/users/{me['id']}", json={"full_name": "Renamed"}, headers=h)
    assert r.status_code == 200
    assert r.get_json()["full_name"] == "Renamed"


def test_cannot_update_other_user(client):
    h_a = _auth(client, "a@x.io")
    h_b = _auth(client, "b@x.io")
    me_b = client.get("/api/v1/auth/me", headers=h_b).get_json()
    r = client.patch(f"/api/v1/users/{me_b['id']}", json={"full_name": "Hax"}, headers=h_a)
    assert r.status_code == 403
```

- [ ] **Step 2: Routes**

```python
from apiflask import APIBlueprint
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.api.v1.users.schemas import (
    UserUpdateSchema, UserListQuerySchema, UserPageSchema,
    UserPublicSchema, ChangePasswordSchema,
)
from app.api.v1.users import service, repository as repo
from app.core.errors import NotFoundError, ForbiddenError
from app.core.pagination import paginate_response

bp = APIBlueprint("users", __name__)


def _public(u):
    return {
        "id": str(u.id), "email": u.email, "full_name": u.full_name,
        "phone": u.phone, "avatar_url": u.avatar_url,
        "skill_level": u.skill_level,
        "roles": [r.name for r in u.roles],
    }


@bp.get("/")
@bp.input(UserListQuerySchema, location="query")
@bp.output(UserPageSchema)
@jwt_required()
def list_users(query_data):
    items, total = repo.list_users(**query_data)
    return paginate_response(
        items=[_public(u) for u in items],
        page=query_data["page"], per_page=query_data["per_page"], total=total,
    )


@bp.get("/<uuid:user_id>")
@bp.output(UserPublicSchema)
@jwt_required()
def get_user(user_id):
    u = repo.get_user(user_id)
    if not u:
        raise NotFoundError("User not found")
    return _public(u)


@bp.patch("/<uuid:user_id>")
@bp.input(UserUpdateSchema)
@bp.output(UserPublicSchema)
@jwt_required()
def update_user(user_id, json_data):
    if str(user_id) != str(get_jwt_identity()):
        raise ForbiddenError("Cannot edit another user's profile")
    u = service.update_profile(user_id, json_data)
    return _public(u)


@bp.post("/<uuid:user_id>/change-password")
@bp.input(ChangePasswordSchema)
@jwt_required()
def change_password(user_id, json_data):
    if str(user_id) != str(get_jwt_identity()):
        raise ForbiddenError("Cannot change another user's password")
    service.change_password(user_id, **json_data)
    return {"ok": True}, 204


@bp.delete("/<uuid:user_id>")
@jwt_required()
def delete_user(user_id):
    if str(user_id) != str(get_jwt_identity()):
        raise ForbiddenError("Cannot delete another user")
    service.soft_delete(user_id)
    return "", 204
```

- [ ] **Step 3: Register blueprint in `_register_blueprints`**

In `app/__init__.py`:
```python
from app.api.v1.users.routes import bp as users_bp
app.register_blueprint(users_bp, url_prefix="/api/v1/users")
```

- [ ] **Step 4: Tests → pass. Commit.**

Suggested: `feat(users): list/get/update/change-password/soft-delete with ownership`. **Wait for user.**

---

## Pattern Reference: Module Skeleton (Phases 4-10 follow this)

Each subsequent module follows this exact shape. **When implementing modules in Phases 4-10, repeat the structure from Tasks 3.1 + 3.2:**

1. Create `app/api/v1/<module>/{__init__.py, schemas.py, repository.py, service.py, routes.py}`
2. Create migration: `flask --app wsgi db migrate -m "add <module>"` then `db upgrade`
3. Register blueprint in `app/__init__.py` `_register_blueprints`
4. Write integration test under `tests/integration/test_<module>.py`
5. Commit (wait for user)

The phases below specify only the **deltas** — model fields, business rules, route signatures, key tests. Boilerplate (auth helper `_auth`, public-shape conversion `_public`, pagination wrapping) is **identical** to Phase 3.

---

## Phase 4 — Sports + Roles Admin

### Task 4.1: Sports module

**Files:** `app/api/v1/sports/{schemas,routes,repository,service}.py`, `tests/integration/test_sports.py`

**Model:** already created in Task 1.4 (`app/models/sport.py`).

**Endpoints:**
- `GET /api/v1/sports` — public list (no auth)
- `GET /api/v1/sports/<id>` — public
- `POST /api/v1/sports` — admin only (`@require_roles("admin")`)
- `PATCH /api/v1/sports/<id>` — admin
- `DELETE /api/v1/sports/<id>` — admin

**Schema fields:** `id (Int)`, `name (String, required, Length 2..64)`, `icon_url (String)`, `default_team_size (Integer, Range 1..50)`.

**Tests (delta):**
- non-admin gets 403 on POST
- admin (seeded) can POST and result has the new id

- [ ] Implement following pattern. Commit: `feat(sports): public listing + admin CRUD`. **Wait.**

### Task 4.2: Roles admin

**Files:** `app/api/v1/roles/{schemas,routes,repository,service}.py`, `tests/integration/test_roles.py`

**Endpoints:**
- `GET /api/v1/roles` — admin only
- `POST /api/v1/users/<user_id>/roles/<role_name>` — admin only, assigns
- `DELETE /api/v1/users/<user_id>/roles/<role_name>` — admin only, revokes

**Tests (delta):** assigning unknown role → 404; assigning then revoking sees the role appear/disappear in `/auth/me`.

- [ ] Implement. Commit: `feat(roles): admin role assignment endpoints`. **Wait.**

---

## Phase 5 — Venues + Fields + Slots

### Task 5.1: Venue/Field/FieldSlot models + migration

**Files:** `app/models/venue.py`, `app/models/field.py`, `app/models/field_slot.py`

**Venue fields:** `id UUID PK`, `name String(255) NOT NULL`, `address String(512) NOT NULL`, `lat Float`, `lng Float`, `owner_id UUID FK→users`, `description Text`, audit + timestamps + soft delete.

**Field fields:** `id UUID PK`, `venue_id UUID FK→venues`, `sport_id Integer FK→sports`, `name String(255)`, `capacity Integer NOT NULL`, `price_per_hour Numeric(10,2)`, `surface_type String(64)`, audit + timestamps + soft delete.

**FieldSlot fields:** `id UUID PK`, `field_id UUID FK→fields`, `day_of_week SmallInt 0..6`, `start_time Time`, `end_time Time`, `is_active Boolean default True`, timestamps. **Constraint:** `start_time < end_time`.

- [ ] Create models, generate + apply migration. Commit: `feat(models): venues, fields, slots`. **Wait.**

### Task 5.2: Venues module

**Endpoints:**
- `GET /venues?lat=&lng=&radius_km=&sport_id=` — public list with optional geo filter
- `GET /venues/<id>` — public
- `POST /venues` — auth, sets `owner_id = current user`, also grants `venue_owner` role
- `PATCH /venues/<id>` — owner only (`@require_owner(loader=repo.get_venue, owner_field="owner_id")`)
- `DELETE /venues/<id>` — owner only, soft delete

**Geo filter:** when `lat`+`lng`+`radius_km` provided, filter using simple Haversine in SQL. Helper in `app/core/geo.py`:

```python
from sqlalchemy import func


def haversine_km(col_lat, col_lng, lat: float, lng: float):
    # Approximate; fine for school project. Returns SQL expression.
    return (
        6371.0 * func.acos(
            func.cos(func.radians(lat))
            * func.cos(func.radians(col_lat))
            * func.cos(func.radians(col_lng) - func.radians(lng))
            + func.sin(func.radians(lat)) * func.sin(func.radians(col_lat))
        )
    )
```

Use in repository: `.filter(haversine_km(Venue.lat, Venue.lng, lat, lng) <= radius_km)`.

**Tests:** create venue → appears in list; PATCH by non-owner → 403; geo filter excludes far venues.

- [ ] Implement. Commit: `feat(venues): CRUD + geo search`. **Wait.**

### Task 5.3: Fields module

**Endpoints (nested under venue):**
- `GET /venues/<venue_id>/fields` — public list
- `POST /venues/<venue_id>/fields` — venue owner only
- `PATCH /fields/<id>` — venue owner only (loader joins venue → owner)
- `DELETE /fields/<id>` — venue owner only

**Tests:** owner can add field; non-owner gets 403.

- [ ] Implement. Commit: `feat(fields): nested CRUD under venues`. **Wait.**

### Task 5.4: Field slots module

**Endpoints:**
- `GET /fields/<field_id>/slots` — public
- `POST /fields/<field_id>/slots` — venue owner
- `DELETE /slots/<id>` — venue owner

**Test:** slot with `start_time >= end_time` → 422.

- [ ] Implement. Commit: `feat(field-slots): availability windows`. **Wait.**

---

## Phase 6 — Teams + Members + Join Requests

### Task 6.1: Models + migration

**Files:** `app/models/team.py`, `app/models/team_member.py`, `app/models/team_join_request.py`

**Team:** `id UUID`, `name String(255) NOT NULL UNIQUE`, `sport_id FK→sports`, `captain_id UUID FK→users`, `skill_level Float`, `description Text`, timestamps + soft delete.

**TeamMember:** composite PK `(team_id, user_id)`, `joined_at TIMESTAMPTZ NOT NULL`, `role_in_team String(32) default 'member'`. **UNIQUE (team_id, user_id)** — prevents joining twice.

**TeamJoinRequest:** `id UUID`, `team_id`, `user_id`, `status enum(pending,accepted,rejected)`, `message Text`, `decided_at TIMESTAMPTZ`, timestamps. **Partial unique index** on `(team_id, user_id) WHERE status = 'pending'`.

Migration must include the partial unique index (raw SQL):

```python
op.execute(
    "CREATE UNIQUE INDEX uq_pending_join "
    "ON team_join_requests (team_id, user_id) WHERE status = 'pending'"
)
```

- [ ] Create + migrate. Commit: `feat(models): teams, members, join requests`. **Wait.**

### Task 6.2: Teams module

**Endpoints:**
- `GET /teams?sport_id=&search=` — public, paginated
- `GET /teams/<id>` — public, includes member list
- `POST /teams` — auth; creates team, sets captain to current user, inserts captain as member, grants `team_captain` role to user
- `PATCH /teams/<id>` — captain only
- `DELETE /teams/<id>` — captain only, soft delete

**Tests:** create → captain is in members; non-captain PATCH → 403.

- [ ] Implement. Commit: `feat(teams): CRUD with captain bootstrap`. **Wait.**

### Task 6.3: Team members + join requests

**Endpoints:**
- `POST /teams/<id>/join-requests` — auth user requests to join. Service:
  - reject if already member → 409
  - reject if pending request exists → 409
  - reject if team is soft-deleted → 404
- `GET /teams/<id>/join-requests` — captain only, lists pending
- `POST /teams/<id>/join-requests/<req_id>/approve` — captain only; transactionally inserts `team_member`, sets request status=`accepted`, `decided_at`
- `POST /teams/<id>/join-requests/<req_id>/reject` — captain only; sets status=`rejected`, `decided_at`
- `DELETE /teams/<id>/members/<user_id>` — captain or self; if captain leaves, raise 409 with message "Transfer captaincy first"

**Tests:**
- duplicate join request → 409
- approve flow inserts `team_member` and changes status
- self-leave works; captain self-leave blocked

- [ ] Implement. Commit: `feat(teams): join requests + member management`. **Wait.**

---

## Phase 7 — Bookings (overlap-prevention is the headline feature)

### Task 7.1: Booking model + GIST exclusion constraint

**File:** `app/models/booking.py`

```python
import uuid
from sqlalchemy import Column, ForeignKey, DateTime, Numeric, String, CheckConstraint, Index
from sqlalchemy.dialects.postgresql import UUID, ExcludeConstraint, TSTZRANGE
from sqlalchemy import func
from app.extensions import db
from app.models._base import TimestampMixin


class Booking(db.Model, TimestampMixin):
    __tablename__ = "bookings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    field_id = Column(UUID(as_uuid=True), ForeignKey("fields.id"), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    start_at = Column(DateTime(timezone=True), nullable=False)
    end_at = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(16), nullable=False, default="confirmed")
    price_total = Column(Numeric(10, 2), nullable=False, default=0)
    match_id = Column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=True)
    created_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    updated_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))

    __table_args__ = (
        CheckConstraint("start_at < end_at", name="ck_bookings_time_order"),
    )
```

**In the migration, add the GIST exclusion constraint manually** (SQLAlchemy can't express it portably for a derived range):

```python
op.execute("""
CREATE EXTENSION IF NOT EXISTS btree_gist;
ALTER TABLE bookings
ADD CONSTRAINT ex_bookings_no_overlap
EXCLUDE USING gist (
    field_id WITH =,
    tstzrange(start_at, end_at, '[)') WITH &&
) WHERE (status <> 'cancelled');
""")
```

- [ ] Create model, generate migration, edit to add the constraint, apply. Commit: `feat(models): bookings with overlap exclusion constraint`. **Wait.**

### Task 7.2: Booking service with transactional overlap check

**File:** `app/api/v1/bookings/service.py`

```python
from datetime import datetime
from sqlalchemy import select, and_
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models.booking import Booking
from app.models.field import Field
from app.core.errors import ConflictError, NotFoundError, ValidationError


def create_booking(*, user_id, field_id, start_at: datetime, end_at: datetime) -> Booking:
    if start_at >= end_at:
        raise ValidationError("start_at must be before end_at",
                              details={"end_at": ["must be after start_at"]})

    with db.session.begin_nested():
        # Lock the field row to serialize concurrent bookings on the same field.
        field = db.session.execute(
            select(Field).where(Field.id == field_id).with_for_update()
        ).scalar_one_or_none()
        if not field:
            raise NotFoundError("Field not found")

        # Application-side check (defense in depth on top of GIST)
        clash = db.session.execute(
            select(Booking).where(
                and_(
                    Booking.field_id == field_id,
                    Booking.status != "cancelled",
                    Booking.start_at < end_at,
                    Booking.end_at > start_at,
                )
            ).limit(1)
        ).scalar_one_or_none()
        if clash:
            raise ConflictError("Time slot conflicts with an existing booking",
                                details={"conflict_with": str(clash.id)})

        booking = Booking(
            user_id=user_id, field_id=field_id,
            start_at=start_at, end_at=end_at,
            status="confirmed",
            price_total=_price(field, start_at, end_at),
            created_by_id=user_id, updated_by_id=user_id,
        )
        db.session.add(booking)
        try:
            db.session.flush()
        except IntegrityError as e:
            db.session.rollback()
            if "ex_bookings_no_overlap" in str(e.orig):
                raise ConflictError("Time slot conflicts with an existing booking") from e
            raise
    db.session.commit()
    return booking


def cancel_booking(*, user_id, booking_id):
    b = db.session.get(Booking, booking_id)
    if not b:
        raise NotFoundError("Booking not found")
    if str(b.user_id) != str(user_id):
        from app.core.errors import ForbiddenError
        raise ForbiddenError("Not your booking")
    b.status = "cancelled"
    db.session.commit()
    return b


def _price(field, start_at, end_at):
    hours = (end_at - start_at).total_seconds() / 3600.0
    return float(field.price_per_hour or 0) * hours
```

- [ ] Implement. Commit: `feat(bookings): transactional create with overlap check`. **Wait.**

### Task 7.3: Booking routes + headline tests

**Files:** `app/api/v1/bookings/{schemas,repository,routes}.py`, `tests/integration/test_booking_conflict.py`

**Endpoints:**
- `POST /bookings` — auth
- `GET /bookings/me` — auth, paginated
- `GET /fields/<id>/bookings?from=&to=` — public
- `POST /bookings/<id>/cancel` — owner only

**Headline test:**
```python
def test_overlapping_booking_returns_409(client, seeded_field):
    h = _auth(client, "ov@x.io")
    body = {
        "field_id": str(seeded_field.id),
        "start_at": "2026-06-01T10:00:00+00:00",
        "end_at":   "2026-06-01T12:00:00+00:00",
    }
    r1 = client.post("/api/v1/bookings", json=body, headers=h)
    assert r1.status_code == 201

    overlap = body | {
        "start_at": "2026-06-01T11:00:00+00:00",
        "end_at":   "2026-06-01T13:00:00+00:00",
    }
    r2 = client.post("/api/v1/bookings", json=overlap, headers=h)
    assert r2.status_code == 409
    assert r2.get_json()["error"]["code"] == "CONFLICT"


def test_adjacent_booking_allowed(client, seeded_field):
    h = _auth(client, "adj@x.io")
    client.post("/api/v1/bookings", json={
        "field_id": str(seeded_field.id),
        "start_at": "2026-06-02T10:00:00+00:00",
        "end_at":   "2026-06-02T11:00:00+00:00",
    }, headers=h)
    r = client.post("/api/v1/bookings", json={
        "field_id": str(seeded_field.id),
        "start_at": "2026-06-02T11:00:00+00:00",
        "end_at":   "2026-06-02T12:00:00+00:00",
    }, headers=h)
    assert r.status_code == 201
```

**Add to `tests/conftest.py`** (booking conflict tests need real Postgres for the GIST constraint — mark `@pytest.mark.integration`):

```python
@pytest.fixture()
def seeded_field(app):
    """Creates one venue + one field owned by a freshly-created venue owner."""
    from app.extensions import db
    from app.models.user import User
    from app.models.role import Role
    from app.models.sport import Sport
    from app.models.venue import Venue
    from app.models.field import Field
    from app.core.security import hash_password

    with app.app_context():
        sport = db.session.query(Sport).filter_by(name="Football").first()
        if not sport:
            sport = Sport(name="Football", default_team_size=11)
            db.session.add(sport)
            db.session.flush()

        owner = User(
            email="owner@x.io",
            password_hash=hash_password("StrongPass1!"),
            full_name="Owner",
        )
        db.session.add(owner)
        db.session.flush()

        venue = Venue(name="V1", address="addr", owner_id=owner.id)
        db.session.add(venue)
        db.session.flush()

        field = Field(
            venue_id=venue.id, sport_id=sport.id,
            name="F1", capacity=10, price_per_hour=20,
        )
        db.session.add(field)
        db.session.commit()
        yield field
```

- [ ] Implement. Commit: `feat(bookings): endpoints + conflict integration tests`. **Wait.**

---

## Phase 8 — Matches + Participants + Matchmaking

### Task 8.1: Models + migration

**Files:** `app/models/match.py`, `app/models/match_participant.py`

**Match:** `id UUID`, `sport_id`, `field_id` (nullable), `scheduled_at TIMESTAMPTZ`, `duration_minutes Integer`, `status enum(scheduled,in_progress,completed,cancelled)`, `match_type enum(casual,competitive)`, `max_players Integer`, audit, timestamps.

**MatchParticipant:** composite PK `(match_id, user_id)`, `team_id` (nullable FK), `joined_at`, `attended Boolean default False`. **UNIQUE (match_id, user_id)**.

- [ ] Create + migrate. Commit: `feat(models): matches and participants`. **Wait.**

### Task 8.2: Matches module (basic CRUD)

**Endpoints:**
- `POST /matches` — auth; create scheduled match. Booking can be linked or auto-created.
- `GET /matches?sport_id=&status=` — public list
- `GET /matches/<id>` — public, includes participants
- `POST /matches/<id>/join` — auth; rejects if already joined or full or status != `scheduled`
- `POST /matches/<id>/leave` — auth
- `PATCH /matches/<id>/status` — match creator or admin; validates allowed transitions (`scheduled → in_progress → completed`, or → `cancelled`)

**Tests:** double-join → 409; join when full → 409; status illegal transition → 422.

- [ ] Implement. Commit: `feat(matches): CRUD + participation`. **Wait.**

### Task 8.3: Matchmaking endpoint

**File:** `app/api/v1/matches/matchmaking.py` (helper module)

**Endpoint:** `GET /matches/matchmaking?sport_id=&max_distance_km=&from=&to=`

**Algorithm (school-project-grade):**

```python
from datetime import datetime
from sqlalchemy import and_, select
from flask import current_app
from app.extensions import db
from app.models.match import Match
from app.models.user import User
from app.core.geo import haversine_km


def find_matches(*, user: User, sport_id: int | None, max_distance_km: float | None,
                 time_from: datetime | None, time_to: datetime | None,
                 limit: int = 10):
    q = (
        select(Match)
        .where(Match.status == "scheduled")
        .where(Match.scheduled_at >= (time_from or datetime.utcnow()))
    )
    if sport_id:
        q = q.where(Match.sport_id == sport_id)
    if time_to:
        q = q.where(Match.scheduled_at <= time_to)

    candidates = list(db.session.execute(q).scalars())

    cfg = current_app.config
    w_skill = cfg["MATCH_WEIGHT_SKILL"]
    w_dist = cfg["MATCH_WEIGHT_DISTANCE"]
    w_time = cfg["MATCH_WEIGHT_SCHEDULE"]

    scored = []
    for m in candidates:
        # 1. Skill score: inverse of |user.skill - avg participant skill|, normalized.
        skill_score = _skill_score(user, m)
        # 2. Distance: 1 if no field/coords; else 1 - min(d/max,1).
        dist_score, dist_km = _distance_score(user, m, max_distance_km)
        if max_distance_km and dist_km is not None and dist_km > max_distance_km:
            continue
        # 3. Schedule: 1 - normalized hours away from "now or requested from".
        sched_score = _schedule_score(m, time_from)

        score = w_skill * skill_score + w_dist * dist_score + w_time * sched_score
        scored.append((score, m))

    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:limit]


def _skill_score(user, match):
    if user.skill_level is None:
        return 0.5
    # average participant skill (or fall back to user skill)
    skills = [p.user.skill_level for p in match.participants if p.user and p.user.skill_level]
    if not skills:
        return 1.0
    avg = sum(skills) / len(skills)
    diff = abs(user.skill_level - avg)
    return max(0.0, 1.0 - diff / 4.0)  # 4.0 = max possible diff (1..5)


def _distance_score(user, match, max_distance_km):
    if not match.field or user.lat is None or user.lng is None:
        return 0.5, None
    venue = match.field.venue
    if venue is None or venue.lat is None or venue.lng is None:
        return 0.5, None
    from math import radians, cos, sin, asin, sqrt
    lat1, lng1 = radians(user.lat), radians(user.lng)
    lat2, lng2 = radians(venue.lat), radians(venue.lng)
    d = 2 * 6371 * asin(sqrt(
        sin((lat2 - lat1) / 2) ** 2 +
        cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    ))
    cap = max_distance_km or 50.0
    return max(0.0, 1.0 - min(d / cap, 1.0)), d


def _schedule_score(match, time_from):
    base = time_from or datetime.utcnow()
    delta_h = abs((match.scheduled_at - base).total_seconds()) / 3600.0
    return max(0.0, 1.0 - min(delta_h / 168.0, 1.0))  # week window
```

**Add to `app/api/v1/matches/schemas.py`:**
```python
from apiflask import Schema
from apiflask.fields import Integer, Float, DateTime
from apiflask.validators import Range


class MatchmakingQuerySchema(Schema):
    sport_id = Integer(load_default=None)
    max_distance_km = Float(load_default=None, validate=Range(min=0, max=500))
    time_from = DateTime(load_default=None, data_key="from")
    time_to = DateTime(load_default=None, data_key="to")
    limit = Integer(load_default=10, validate=Range(min=1, max=50))
```

**Routes addition (in `app/api/v1/matches/routes.py`):**
```python
from app.api.v1.matches.schemas import MatchmakingQuerySchema
from app.api.v1.matches.matchmaking import find_matches
from app.auth.repository import get_user_by_id
from flask_jwt_extended import jwt_required, get_jwt_identity


@bp.get("/matchmaking")
@bp.input(MatchmakingQuerySchema, location="query")
@jwt_required()
def matchmaking(query_data):
    user = get_user_by_id(get_jwt_identity())
    results = find_matches(user=user, **query_data)
    return {"items": [
        {"score": round(s, 4), "match": _match_public(m)} for s, m in results
    ]}


def _match_public(m):
    return {
        "id": str(m.id),
        "sport_id": m.sport_id,
        "field_id": str(m.field_id) if m.field_id else None,
        "scheduled_at": m.scheduled_at.isoformat(),
        "duration_minutes": m.duration_minutes,
        "status": m.status,
        "match_type": m.match_type,
        "max_players": m.max_players,
    }
```

**Tests (matchmaking):**
- nearer match scores higher than far
- excluded by `max_distance_km`
- skill closer to user → higher score

- [ ] Implement. Commit: `feat(matches): matchmaking endpoint with weighted scoring`. **Wait.**

---

## Phase 9 — Reviews (participation-gated)

### Task 9.1: Review model + migration

**File:** `app/models/review.py`

```python
import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from app.extensions import db
from app.models._base import TimestampMixin, SoftDeleteMixin


class Review(db.Model, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "reviews"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    target_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    target_venue_id = Column(UUID(as_uuid=True), ForeignKey("venues.id"), nullable=True)
    match_id = Column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=True)
    rating = Column(Integer, nullable=False)
    comment = Column(String(2000), nullable=True)

    __table_args__ = (
        CheckConstraint(
            "(target_user_id IS NULL) <> (target_venue_id IS NULL)",
            name="ck_reviews_one_target",
        ),
        CheckConstraint("rating BETWEEN 1 AND 5", name="ck_reviews_rating_range"),
    )
```

- [ ] Create + migrate. Commit: `feat(models): reviews with target XOR check`. **Wait.**

### Task 9.2: Review service with permission gate

**File:** `app/api/v1/reviews/service.py`

```python
from sqlalchemy import select, and_
from app.extensions import db
from app.models.review import Review
from app.models.match import Match
from app.models.match_participant import MatchParticipant
from app.models.booking import Booking
from app.core.errors import ForbiddenError, ValidationError, ConflictError


def create_user_review(*, reviewer_id, target_user_id, match_id, rating, comment):
    if str(reviewer_id) == str(target_user_id):
        raise ValidationError("Cannot review yourself")
    # both must have participated in the same completed match
    rows = db.session.execute(
        select(MatchParticipant.user_id).where(
            and_(
                MatchParticipant.match_id == match_id,
                MatchParticipant.user_id.in_([reviewer_id, target_user_id]),
            )
        )
    ).scalars().all()
    if set(map(str, rows)) != {str(reviewer_id), str(target_user_id)}:
        raise ForbiddenError("Both users must have participated in the match")

    match = db.session.get(Match, match_id)
    if not match or match.status != "completed":
        raise ForbiddenError("Match must be completed")

    if db.session.execute(
        select(Review.id).where(
            and_(
                Review.reviewer_id == reviewer_id,
                Review.target_user_id == target_user_id,
                Review.match_id == match_id,
                Review.deleted_at.is_(None),
            )
        )
    ).first():
        raise ConflictError("You already reviewed this user for this match")

    r = Review(
        reviewer_id=reviewer_id,
        target_user_id=target_user_id,
        match_id=match_id,
        rating=rating,
        comment=comment,
    )
    db.session.add(r)
    db.session.commit()
    return r


def create_venue_review(*, reviewer_id, target_venue_id, rating, comment):
    # eligible if reviewer has a confirmed booking in this venue that has ended
    from datetime import datetime, UTC
    from app.models.field import Field
    eligible = db.session.execute(
        select(Booking.id)
        .join(Field, Booking.field_id == Field.id)
        .where(
            and_(
                Booking.user_id == reviewer_id,
                Field.venue_id == target_venue_id,
                Booking.status == "confirmed",
                Booking.end_at < datetime.now(UTC),
            )
        ).limit(1)
    ).first()
    if not eligible:
        raise ForbiddenError("Must have completed a booking at this venue first")

    r = Review(
        reviewer_id=reviewer_id,
        target_venue_id=target_venue_id,
        rating=rating, comment=comment,
    )
    db.session.add(r)
    db.session.commit()
    return r


def average_for_user(user_id) -> float | None:
    from sqlalchemy import func
    avg = db.session.execute(
        select(func.avg(Review.rating)).where(
            Review.target_user_id == user_id,
            Review.deleted_at.is_(None),
        )
    ).scalar()
    return float(avg) if avg is not None else None


def average_for_venue(venue_id) -> float | None:
    from sqlalchemy import func
    avg = db.session.execute(
        select(func.avg(Review.rating)).where(
            Review.target_venue_id == venue_id,
            Review.deleted_at.is_(None),
        )
    ).scalar()
    return float(avg) if avg is not None else None
```

- [ ] Implement. Commit: `feat(reviews): service with participation gate`. **Wait.**

### Task 9.3: Review routes + permission test

**Endpoints:**
- `POST /reviews/users` body: `{target_user_id, match_id, rating, comment}`
- `POST /reviews/venues` body: `{target_venue_id, rating, comment}`
- `GET /users/<id>/reviews` — paginated + average
- `GET /venues/<id>/reviews` — paginated + average

**Add to `tests/conftest.py`:**

```python
@pytest.fixture()
def two_users(client):
    """Registers and logs in two users. Returns (auth_a, a_id, auth_b, b_id)."""
    def _register(email):
        client.post("/api/v1/auth/register", json={
            "email": email, "password": "StrongPass1!", "full_name": email
        })
        tok = client.post("/api/v1/auth/login", json={
            "email": email, "password": "StrongPass1!"
        }).get_json()
        h = {"Authorization": f"Bearer {tok['access_token']}"}
        me = client.get("/api/v1/auth/me", headers=h).get_json()
        return h, me["id"]

    h_a, a_id = _register("a@x.io")
    h_b, b_id = _register("b@x.io")
    return h_a, a_id, h_b, b_id


@pytest.fixture()
def completed_match_for_two(app, two_users, seeded_field):
    """Two users participating in a single completed match. Returns (auth_a, b_id, match_id)."""
    from app.extensions import db
    from app.models.match import Match
    from app.models.match_participant import MatchParticipant
    from datetime import datetime, UTC, timedelta
    h_a, a_id, _h_b, b_id = two_users
    with app.app_context():
        m = Match(
            sport_id=seeded_field.sport_id,
            field_id=seeded_field.id,
            scheduled_at=datetime.now(UTC) - timedelta(hours=2),
            duration_minutes=60,
            status="completed",
            match_type="casual",
            max_players=10,
        )
        db.session.add(m)
        db.session.flush()
        db.session.add(MatchParticipant(match_id=m.id, user_id=a_id))
        db.session.add(MatchParticipant(match_id=m.id, user_id=b_id))
        db.session.commit()
        match_id = str(m.id)
    return h_a, b_id, match_id
```

**Tests:**
```python
def test_cannot_review_user_without_shared_match(client, two_users):
    h_a, _a_id, _h_b, b_id = two_users
    r = client.post("/api/v1/reviews/users", json={
        "target_user_id": b_id, "match_id": "00000000-0000-0000-0000-000000000000",
        "rating": 5, "comment": "great"
    }, headers=h_a)
    assert r.status_code == 403


def test_can_review_user_after_completed_match(client, completed_match_for_two):
    h_a, b_id, match_id = completed_match_for_two
    r = client.post("/api/v1/reviews/users", json={
        "target_user_id": b_id, "match_id": match_id, "rating": 5, "comment": "g"
    }, headers=h_a)
    assert r.status_code == 201
```

- [ ] Implement. Commit: `feat(reviews): endpoints with participation-gated permission`. **Wait.**

---

## Phase 10 — Light Modules (happy-path only)

For each: model, migration, schemas, repo, service (thin), routes, **one** integration test (happy path). Follow Pattern Reference.

### Task 10.1: Favorites
- Model `favorites`: `id BigInt`, `user_id`, `target_type ('venue'|'team'|'field')`, `target_id UUID`, `created_at`. UNIQUE (user_id, target_type, target_id).
- Endpoints: `POST /favorites`, `DELETE /favorites/<id>`, `GET /favorites/me`.
- Test: add → list contains it; duplicate → 409.
- [ ] Commit: `feat(favorites): polymorphic favorites`. **Wait.**

### Task 10.2: Notifications
- Model `notifications`: `id BigInt`, `user_id`, `type String(64)`, `payload JSONB`, `read_at`, `created_at`.
- Endpoints: `GET /notifications/me?unread=true`, `POST /notifications/<id>/read`, `POST /notifications/read-all`.
- Service helper `notify(user_id, type, payload)` for internal calls (used by booking confirmations etc., wired opportunistically).
- Test: list returns own only; mark-read sets `read_at`.
- [ ] Commit: `feat(notifications): DB-backed inbox`. **Wait.**

### Task 10.3: Achievements
- Models `achievements` (id, code unique, name, description, icon_url, criteria JSONB) and `user_achievements` (composite PK).
- Endpoints: `GET /achievements`, `GET /users/<id>/achievements`, admin `POST/PATCH/DELETE /achievements`. `POST /users/<id>/achievements/<code>` admin-grant.
- Test: admin can grant; user list shows it.
- [ ] Commit: `feat(achievements): CRUD + admin grant`. **Wait.**

### Task 10.4: Reports
- Model `reports`: `id UUID`, `reporter_id`, `target_type ('user'|'venue'|'team')`, `target_id UUID`, `reason String(255)`, `description Text`, `status enum(open, reviewing, resolved, dismissed)`, `resolution_notes Text`, audit, timestamps.
- Endpoints: `POST /reports`, admin `GET /reports?status=`, admin `PATCH /reports/<id>` (status + notes).
- Test: user can submit, admin can resolve.
- [ ] Commit: `feat(reports): user submission + admin resolution`. **Wait.**

### Task 10.5: User availability
- Model `user_availability`: `id BigInt`, `user_id`, `day_of_week 0..6`, `start_time`, `end_time`. Unique (user_id, day_of_week, start_time).
- Endpoints: `GET /users/<id>/availability` (public), `PUT /users/me/availability` (replaces full week).
- Test: PUT then GET returns same.
- [ ] Commit: `feat(availability): weekly schedule`. **Wait.**

---

## Phase 11 — Demo Seed, Docker, README

### Task 11.1: Extended seed (demo data)

**File:** modify `app/seeds/seed.py` — add after admin: 5 sports (already), 10 demo users (varied skill, scattered coordinates around Oradea), 3 venues with 6 fields, slot windows, 2 teams with members, 3 scheduled matches, 1 completed match with 2 participants (for review demos), 5 sample reviews.

- [ ] Implement. Re-run `flask --app wsgi seed`. Commit: `feat(seeds): full demo dataset`. **Wait.**

### Task 11.2: Dockerfile

**File:** `Dockerfile`

```dockerfile
FROM python:3.12-slim AS base
WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["sh", "-c", "flask --app wsgi db upgrade && flask --app wsgi seed && gunicorn -b 0.0.0.0:5000 -w 4 wsgi:app"]
```

Add `gunicorn==23.0.0` to `requirements.txt`.

- [ ] Commit: `chore(docker): Dockerfile with migrate+seed+gunicorn entry`. **Wait.**

### Task 11.3: docker-compose.yml

**File:** `docker-compose.yml`

```yaml
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: sportshub
      POSTGRES_PASSWORD: sportshub
      POSTGRES_DB: sportshub
    ports: ["5432:5432"]
    volumes: ["postgres-data:/var/lib/postgresql/data"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U sportshub"]
      interval: 5s
      retries: 10

  api:
    build: .
    depends_on:
      db: { condition: service_healthy }
    environment:
      FLASK_ENV: development
      DATABASE_URL: postgresql+psycopg://sportshub:sportshub@db:5432/sportshub
      SECRET_KEY: dev-secret-key-padding-padding-32
      JWT_SECRET_KEY: dev-jwt-secret-padding-padding-32
      CORS_ORIGINS: http://localhost:4200
    ports: ["5000:5000"]

volumes:
  postgres-data:
```

- [ ] Commit: `chore(docker): compose with postgres and healthcheck`. **Wait.**

### Task 11.4: README + Angular integration appendix

**File:** `README.md`

Sections to write (plain markdown — show real commands):
1. **Overview** — what SportsHub is, tech stack, link to design spec.
2. **Quick start (Docker):** `docker compose up --build` → API at `http://localhost:5000`, Swagger at `/docs`.
3. **Quick start (local):** create venv, install requirements, run postgres in docker, copy `.env.example` to `.env`, `flask --app wsgi db upgrade`, `flask --app wsgi seed`, `flask --app wsgi run`.
4. **Running tests:** `pytest`, mark integration: `pytest -m integration` (needs Postgres up).
5. **Project layout** — annotated tree.
6. **Auth flow** — register → login → use access in `Authorization: Bearer …` → refresh on 401 → logout.
7. **Default credentials:** `admin@sportshub.local` / `Admin1234!`.
8. **Angular integration appendix:**
   - Endpoint list grouped by feature
   - JSON contracts → see Swagger UI at `/docs`
   - Auth flow diagram (text-based ASCII)
   - Recommended guards (`AuthGuard`, `RoleGuard`) — sketch interface
   - Pagination shape repeated here for copy-paste into Angular service
   - Error envelope repeated here, with example mapping `details.email` → `formGroup.get('email').setErrors(...)`.
9. **Environment variables** — table with name, default, required-in-prod.
10. **Migrations** — `flask db migrate -m "..."`, `db upgrade`, `db downgrade`.

- [ ] Write README. Commit: `docs: README with run instructions and Angular appendix`. **Wait.**

---

## Phase 12 — Final Polish

### Task 12.1: Run full test suite + ruff

- [ ] Run:
```bash
pytest --cov=app --cov-report=term-missing
ruff check .
ruff format --check .
```
Expected: all tests pass, ruff clean. Coverage on services/routes ≥ 70%.

- [ ] If ruff complains, run `ruff format .` and commit fixes. Suggested: `style: ruff autoformat`.

### Task 12.2: Smoke-test Swagger

- [ ] `docker compose up --build`
- [ ] Visit `http://localhost:5000/docs` — verify all modules show endpoints with documented schemas.
- [ ] Try register → login → me from Swagger UI.

### Task 12.3: Final commit + handoff

- [ ] Verify `.env` is gitignored, no secrets committed.
- [ ] Suggested final commit if any tweaks: `chore: final polish before submission`. **Wait for user.**
- [ ] Update `docs/knowledge-tracker.md` and `docs/concepts-review.md` if they exist (per user CLAUDE.md). If they don't, **ask the user** before creating.

---

## Self-Review Checklist (executor: do NOT skip)

Before declaring done, verify:

- [ ] **Spec coverage:** every entity in spec §3.2 has a model file. Every endpoint in spec §6 returns 2xx for happy path.
- [ ] **Constraints:** `bookings` has the GIST exclusion constraint (check the migration), `reviews` has the XOR check, `team_join_requests` has the partial unique index, `team_members` has unique (team_id, user_id).
- [ ] **Auth:** rate limits live on `/auth/login` and `/auth/register`. Logout revokes refresh + blocklists access. Refresh rotation invalidates the old refresh.
- [ ] **Error envelope** is consistent across all modules — every 4xx/5xx returns `{ "error": { "code", "message", "details" } }`.
- [ ] **Pagination shape** is consistent on every list endpoint.
- [ ] **No `.env`, `CLAUDE.md`, or `.claude/`** in commits — verify with `git ls-files`.
- [ ] **Swagger** lists every public endpoint.
- [ ] **Seed** populates: roles, sports, admin, demo users, venues, fields, teams, matches, reviews.
