# AuthAthorApp - Authentication and Authorization System

## Description

Backend application with custom role-based authentication and authorization system (RBAC). Built with FastAPI + PostgreSQL + SQLAlchemy.

## Access System Architecture

### Role-Based Access Control (RBAC)

The system uses a role-based access model with three levels:

- **`admin`** - full access to all resources
- **`manager`** - access to catalog management + personal data
- **`guest`** - read-only access to catalog + personal data

### Database Schema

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
| `/auth/delete/{user_id}` | DELETE | Admin | Delete user |

### Security System

#### Two-Level `is_active` Protection

1. **In `authenticate_user`** - blocks login for deleted users
2. **In `get_current_active_user`** - additional check for protected endpoints

#### JWT Authentication

- Tokens stored in HTTP-only cookies
- Expiration: 30 days
- Algorithm: HS256
- `sub` field contains user ID

#### Password Hashing

- Algorithm: bcrypt
- Automatic salt
- Verification during authentication

## Technologies

- **FastAPI** - web framework
- **PostgreSQL** - database
- **SQLAlchemy** - ORM
- **Alembic** - migrations
- **PyJWT** - JWT authentication tokens
- **bcrypt** - password hashing
- **Pydantic** - data validation
- **Poetry** - dependency management

## Installation and Setup

### Docker Deployment (recommended)

1. Configure environment variables:
```bash
# Create .env file with settings
cat > .env << 'EOF'
DB_HOST=postgres
DB_PORT=5432
DB_NAME=authathorapp
DB_USER=postgres
DB_PASSWORD=password
SECRET_KEY=your-super-secret-key-change-in-production-min-32-chars
ALGORITHM=HS256
EOF

# Edit .env file - change passwords and secret keys
nano .env
```

2. Start all services:
```bash
docker-compose up -d
```

5. **API available at:** http://localhost:8000
6. **Swagger UI:** http://localhost:8000/docs

## Test Data

After running through Docker, the following data is automatically loaded:

- **admin@example.com** / admin123 (admin)
- **manager@example.com** / manager123 (manager)
- **guest@example.com** / guest123 (guest)
- **deleted@example.com** / deleted123 (inactive user)

Data is loaded from `db_loaddata.json` file

## Implementation Features

1. **Custom authorization system** - doesn't use framework's built-in capabilities
2. **Flexible role model** - easily extensible with new roles
3. **Two-level protection** - activity check at authentication and authorization levels
4. **Soft deletion** - users are deactivated but remain in database
5. **Data validation** - Pydantic schemas with custom validators
6. **Security** - HTTP-only cookies, bcrypt, PyJWT
7. **Modern dependencies** - PyJWT instead of python-jose for better support

## 👨‍💻 Author

- **Name:** srt-2000
- **Email:** srt2000888@gmail.ru
