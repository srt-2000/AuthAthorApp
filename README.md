# AuthAthorApp - Authentication and Authorization System

## Description

Backend-only REST API with custom role-based authentication and authorization system (RBAC). No frontend included. Built with FastAPI + PostgreSQL + SQLAlchemy.

## Access System Architecture

### Role-Based Access Control (RBAC)

The system uses a role-based access model with three levels:

- **`admin`** - full access to all resources
- **`manager`** - access to catalog management + personal data
- **`guest`** - read-only access to catalog + personal data

### Database Schema

> `created_at` and `updated_at` exist in the database (Alembic migrations) but are not exposed in SQLAlchemy models or API responses.

```mermaid
erDiagram
    user {
        int id PK "SERIAL PRIMARY KEY"
        string name "VARCHAR(255) NOT NULL"
        string email UK "VARCHAR(255) UNIQUE NOT NULL"
        string password "VARCHAR(255) NOT NULL"
        role_enum role "ENUM NOT NULL DEFAULT 'guest'"
        boolean is_active "BOOLEAN NOT NULL DEFAULT true"
        timestamp created_at "TIMESTAMP DEFAULT NOW()"
        timestamp updated_at "TIMESTAMP DEFAULT NOW()"
    }
    
    item {
        int id PK "SERIAL PRIMARY KEY"
        string item_name "VARCHAR(100) NOT NULL"
        text item_description "TEXT"
        timestamp created_at "TIMESTAMP DEFAULT NOW()"
        timestamp updated_at "TIMESTAMP DEFAULT NOW()"
    }
    
    role_enum {
        string admin
        string manager
        string guest
    }
    
    user }o--|| role_enum : "uses"
```

### Resource Access Rules

#### Catalog (`/catalog`)

| Endpoint | Method | Access | Description |
|----------|-------|--------|----------|
| `/` | GET | Public | Get all items |
| `/{item_id}` | GET | Public | Get item by ID |
| `/create_item` | POST | Manager, Admin | Create item |
| `/update_item/{item_id}` | PUT | Manager, Admin | Update item |
| `/delete/{item_id}` | DELETE | Manager, Admin | Delete item |

#### Users (`/auth`)

| Endpoint | Method | Access | Description |
|----------|-------|--------|----------|
| `/register/` | POST | Public | Register new user |
| `/login/` | POST | Public | Login to system |
| `/logout/` | POST | Active user | Logout from system |
| `/me/` | GET | Active user | Get own profile |
| `/me/update` | PATCH | Active user | Update own profile |
| `/me/delete` | PATCH | Active user | Soft delete account |
| `/all_users/` | GET | Admin | Get all users |
| `/update_user/{user_id}` | PUT | Admin | Update user (admin) |
| `/delete/{user_id}` | DELETE | Admin | Delete user |

### Security System

#### Two-Level `is_active` Protection

1. **In `authenticate_user`** - blocks login for deleted users
2. **In `get_current_active_user`** - additional check for protected endpoints

#### JWT Authentication

- Tokens stored in HTTP-only cookie `users_access_token`
- Cookie-only auth for protected endpoints (no Bearer header)
- On login, token is set in cookie and also returned in response body: `{"ok": true, "access_token": "...", "refresh_token": null, ...}`
- Expiration: 30 days
- Algorithm: HS256
- `sub` field contains user ID

#### Password Hashing

- Algorithm: bcrypt via passlib
- Automatic salt
- Verification during authentication

## Technologies

- **FastAPI** - web framework
- **Uvicorn** - ASGI server
- **PostgreSQL 17** - database
- **SQLAlchemy** - async ORM
- **asyncpg** - async PostgreSQL driver
- **Alembic** - migrations
- **PyJWT** - JWT authentication tokens
- **passlib + bcrypt** - password hashing
- **Pydantic** - data validation
- **pydantic-settings** - environment configuration
- **UV** - dependency management (`pyproject.toml` + `uv.lock`)

## Installation and Setup

### Docker Deployment (recommended)

1. Create `.env` from the template and edit values:

```bash
cp .example_env .env
nano .env
```

Example for Docker (use `KEY=value` format without spaces):

```
DB_HOST=postgres
DB_PORT=5432
DB_NAME=authathorapp
DB_USER=postgres
DB_PASSWORD=password
SECRET_KEY=your-super-secret-key-change-in-production-min-32-chars
ALGORITHM=HS256
```

> `DB_PORT=5432` is the **internal** port inside the Docker network. Postgres is exposed on the host at `localhost:5433`.

2. Start all services:

```bash
docker compose up -d
```

3. Wait for one-shot init containers `migrations` and `loaddata` to complete successfully.

4. **API available at:** http://localhost:8000

5. **Swagger UI:** http://localhost:8000/docs

### Docker Services

| Service | Container | Purpose | Ports |
|---------|-----------|---------|-------|
| `postgres` | `postgres_AAApp` | PostgreSQL 17 Alpine, volume `postgres_data_AAApp` | `5433:5432` |
| `migrations` | `migrations_AAApp` | One-shot: `alembic upgrade head` | — |
| `loaddata` | `loaddata_AAApp` | One-shot: `python load_testdata.py` | — |
| `app` | `authathorapp` | FastAPI via uvicorn | `8000:8000` |

Startup order:

```mermaid
flowchart TD
  postgres[postgres]
  migrations[migrations]
  loaddata[loaddata]
  app[app]

  postgres -->|healthy| migrations
  migrations -->|completed| loaddata
  postgres -->|healthy| app
  migrations -->|completed| app
  loaddata -->|completed| app
```

Details:

- Single `Dockerfile` builds images for `app`, `migrations`, and `loaddata` (different `command` in compose)
- Dependencies installed via `uv sync --frozen` from `pyproject.toml` + `uv.lock`
- Non-root user `appuser` (uid 1000)
- Network `dbnet`, restart policies: postgres `always`, app `unless-stopped`
- `loaddata` is idempotent — skips loading if users already exist

### Useful Commands

```bash
docker compose logs -f app          # API logs
docker compose ps                   # service status
docker compose down                 # stop services
docker compose down -v              # stop and remove volume (reset DB)
```

## Test Data

After `migrations` completes, the `loaddata` service loads seed data from `db_loaddata.json` if the users table is empty. On subsequent starts, loading is skipped.

**Users:**

- **admin@example.com** / admin123 (admin)
- **manager@example.com** / manager123 (manager)
- **guest@example.com** / guest123 (guest)
- **deleted@example.com** / deleted123 (guest, `is_active=false`)

**Catalog items:** 5 sample products (laptop, smartphone, headphones, monitor, keyboard).

## Implementation Features

1. **Custom authorization system** - doesn't use framework's built-in capabilities
2. **Flexible role model** - easily extensible with new roles
3. **Two-level protection** - activity check at authentication and authorization levels
4. **Soft deletion** - users are deactivated but remain in database
5. **Data validation** - Pydantic schemas with custom validators
6. **Security** - HTTP-only cookies, passlib/bcrypt, PyJWT
7. **Modern dependencies** - PyJWT instead of python-jose for better support

## Author

- **Name:** srt-2000
- **Email:** srt2000888@gmail.ru
