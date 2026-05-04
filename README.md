# Assessment API

Production-grade RESTful API for Products management built with FastAPI, SQLAlchemy 2.x (async), PostgreSQL, and JWT authentication.

## Tech Stack

- **Python** 3.12
- **FastAPI** + Uvicorn/Gunicorn
- **SQLAlchemy 2.x** async API with `asyncpg`
- **Alembic** for database migrations
- **Pydantic v2** for validation
- **python-jose** for JWT, **passlib[bcrypt]** for password hashing
- **structlog** for structured JSON logging
- **slowapi** for rate limiting
- **pytest** + **pytest-asyncio** + **httpx** for testing
- **ruff** + **mypy** for linting and type checking
- **Docker** multi-stage build + **Docker Compose**

## Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip
- Docker & Docker Compose (for containerized run)
- PostgreSQL 14+ (for local run without Docker)

## Environment Variables

Copy `.env.example` to `.env` and update values:

```bash
cp .env.example .env
```

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql+asyncpg://...` | PostgreSQL async connection URL |
| `SECRET_KEY` | — | JWT signing secret (min 32 chars) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `15` | Access token TTL |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Refresh token TTL |
| `ALLOWED_ORIGINS` | `http://localhost:3000,...` | Comma-separated CORS origins |
| `APP_ENV` | `development` | `development` or `production` |
| `RATE_LIMIT_PER_MINUTE` | `60` | Auth endpoint rate limit |

## Running Locally (without Docker)

```bash
# Install dependencies
uv venv
uv pip install -e ".[dev]"

# Activate venv
# Windows:
.venv\Scripts\activate
# Unix:
source .venv/bin/activate

# Apply migrations
alembic upgrade head

# Start dev server
uvicorn app.main:app --reload --port 8000
```

API docs available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Running with Docker Compose

```bash
cp .env.example .env
# Edit .env with your SECRET_KEY and other settings

docker compose up --build
```

This will:
1. Start PostgreSQL
2. Run `alembic upgrade head` (migrate service)
3. Start the API on port 8000

## Running Tests

```bash
# Unit + API tests (uses SQLite)
pytest

# With coverage report
pytest --cov=app --cov-report=html

# Integration tests against real PostgreSQL (set TEST_DATABASE_URL)
TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/test_db pytest tests/integration/
```

## Applying Alembic Migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Create a new migration (after changing models)
alembic revision --autogenerate -m "description"

# Downgrade one step
alembic downgrade -1
```

## API Endpoints

All endpoints are prefixed with `/api/v1`.

### Auth

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/auth/register` | Register new user |
| `POST` | `/auth/login` | Obtain access + refresh tokens |
| `POST` | `/auth/refresh` | Rotate refresh token |
| `POST` | `/auth/logout` | Revoke refresh token |

### Products

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/products?page=1&size=20&sort=-created_on` | List (paginated) |
| `GET` | `/products/{id}` | Get one |
| `POST` | `/products` | Create |
| `PUT` | `/products/{id}` | Replace |
| `PATCH` | `/products/{id}` | Partial update |
| `DELETE` | `/products/{id}` | Delete |
| `GET` | `/products/{id}/items` | List items |
| `POST` | `/products/{id}/items` | Add item |

### Items

| Method | Endpoint | Description |
|---|---|---|
| `PUT` | `/items/{id}` | Update item quantity |
| `DELETE` | `/items/{id}` | Delete item |

## Auth Flow

1. Register a user via `POST /api/v1/auth/register`
2. Login via `POST /api/v1/auth/login` → receive `access_token` (15 min) and `refresh_token` (7 days)
3. Use `Authorization: Bearer <access_token>` header on protected endpoints
4. Refresh via `POST /api/v1/auth/refresh` with the refresh token to get new token pair (rotation)
5. Logout via `POST /api/v1/auth/logout` to revoke the refresh token

## Docker Image Build

```bash
# Build production image
docker build -t assessment-api:latest .

# Run standalone
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://... \
  -e SECRET_KEY=your-secret \
  assessment-api:latest
```

The Dockerfile uses a multi-stage build: stage 1 installs dependencies with `uv`, stage 2 copies only the virtualenv and app code into a slim Python image. The app runs as a non-root user.
