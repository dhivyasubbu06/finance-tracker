# Finance Tracker API

A Python-powered RESTful finance tracking system built with **FastAPI**, **SQLAlchemy**, and **SQLite**. Supports JWT authentication, role-based access control (RBAC), full CRUD operations, filtering, pagination, financial analytics, and CSV/JSON export.

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Tech Stack](#tech-stack)
3. [Project Structure](#project-structure)
4. [Setup & Installation](#setup--installation)
5. [Running the Application](#running-the-application)
6. [Seed Data](#seed-data)
7. [API Documentation](#api-documentation)
8. [Authentication & Roles](#authentication--roles)
9. [API Endpoints Reference](#api-endpoints-reference)
10. [Testing](#testing)
11. [Assumptions](#assumptions)
12. [Design Decisions](#design-decisions)

---

## Architecture Overview

```
Client ──▶ FastAPI Router ──▶ Service Layer ──▶ SQLAlchemy ORM ──▶ SQLite
               │
          Pydantic Schemas
          (validation layer)
```

The application follows a **layered architecture**:

| Layer | Responsibility |
|-------|---------------|
| **Routers** | HTTP request handling, dependency injection |
| **Schemas** | Input validation & response serialization (Pydantic) |
| **Services** | Business logic, analytics computation, auth utilities |
| **Models** | Database schema definitions (SQLAlchemy ORM) |
| **Database** | Session management, engine configuration |

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Framework | FastAPI 0.115 |
| ORM | SQLAlchemy 2.0 |
| Database | SQLite (easily swappable to PostgreSQL) |
| Auth | JWT via python-jose + bcrypt |
| Validation | Pydantic v2 |
| Testing | pytest + FastAPI TestClient |
| Docs | Auto-generated Swagger UI + ReDoc |

---

## Project Structure

```
finance_system/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py             # Settings via pydantic-settings
│   ├── database.py           # Engine, session, Base
│   ├── models/
│   │   ├── user.py           # User model with Role enum
│   │   └── transaction.py    # Transaction model with Type & Category enums
│   ├── schemas/
│   │   ├── user.py           # User request/response schemas
│   │   └── transaction.py    # Transaction request/response schemas
│   ├── services/
│   │   ├── auth.py           # JWT, password hashing, RBAC dependencies
│   │   └── analytics.py      # Summary, breakdown, monthly totals
│   └── routers/
│       ├── auth.py           # Register, login, profile
│       ├── users.py          # Admin user management
│       ├── transactions.py   # CRUD + filtering + pagination
│       ├── analytics.py      # Financial summaries & insights
│       └── export.py         # CSV / JSON export
├── tests/
│   ├── conftest.py           # Shared fixtures, test DB setup
│   ├── test_auth.py          # Authentication tests
│   ├── test_transactions.py  # Transaction CRUD & RBAC tests
│   └── test_analytics.py     # Analytics tests
├── seed_data/
│   └── seed.py               # Populates DB with sample data
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Setup & Installation

### Prerequisites

- Python 3.10+
- pip

### Steps

```bash
# 1. Clone the repository
git clone <repo-url>
cd finance_system

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy environment config
cp .env.example .env
# Edit .env to set a strong SECRET_KEY for production
```

---

## Running the Application

```bash
# Start the development server
uvicorn app.main:app --reload --port 8000
```

The API is now accessible at **http://localhost:8000**

- Swagger UI:  http://localhost:8000/docs
- ReDoc:       http://localhost:8000/redoc

---

## Seed Data

Populate the database with sample users and 60 transactions:

```bash
python -m seed_data.seed
```

### Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |
| Analyst | `analyst` | `analyst123` |
| Viewer | `viewer` | `viewer123` |

---

## Authentication & Roles

### Authentication Flow

1. **Register** → `POST /api/v1/auth/register`
2. **Login** → `POST /api/v1/auth/login` → returns JWT
3. **Use token** → `Authorization: Bearer <token>` header

### Role-Based Access Control

| Action | Viewer | Analyst | Admin |
|--------|--------|---------|-------|
| View transactions | ✅ | ✅ | ✅ |
| View basic summary | ✅ | ✅ | ✅ |
| View recent activity | ✅ | ✅ | ✅ |
| Category breakdown | ❌ | ✅ | ✅ |
| Monthly analytics | ❌ | ✅ | ✅ |
| Create transactions | ❌ | ❌ | ✅ |
| Update transactions | ❌ | ❌ | ✅ |
| Delete transactions | ❌ | ❌ | ✅ |
| Manage users | ❌ | ❌ | ✅ |
| Export data | ✅ | ✅ | ✅ |

---

## API Endpoints Reference

### Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login, receive JWT |
| GET | `/api/v1/auth/me` | Current user profile |

### Users (Admin only)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/users/` | List all users |
| DELETE | `/api/v1/users/{id}` | Delete a user |

### Transactions
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/transactions/` | List with filters & pagination |
| POST | `/api/v1/transactions/` | Create (Admin) |
| GET | `/api/v1/transactions/{id}` | Get by ID |
| PUT | `/api/v1/transactions/{id}` | Update (Admin) |
| DELETE | `/api/v1/transactions/{id}` | Delete (Admin) |

**Query Parameters for listing:**
- `type` — `income` or `expense`
- `category` — any valid category enum
- `start_date` / `end_date` — ISO datetime
- `min_amount` / `max_amount` — float
- `page` (default 1) / `per_page` (default 20, max 100)

### Analytics
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/analytics/summary` | Total income, expenses, balance |
| GET | `/api/v1/analytics/category-breakdown` | By category (Analyst+) |
| GET | `/api/v1/analytics/monthly?year=2025` | Monthly totals (Analyst+) |
| GET | `/api/v1/analytics/recent?limit=10` | Recent transactions |

### Export
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/export/csv` | Download CSV |
| GET | `/api/v1/export/json` | Download JSON |

---

## Testing

```bash
# Run all tests
pytest -v

# Run with coverage
pytest --cov=app -v
```

### Test Coverage

- **Authentication**: register, login, duplicate prevention, invalid credentials, unauthenticated access
- **Transactions**: CRUD operations, role enforcement, filtering, validation (negative amounts)
- **Analytics**: summary correctness, role-based access to detailed insights

---

## Assumptions

1. **Single-user transactions**: Each user manages only their own financial records. There is no shared or organizational view.
2. **Fixed categories**: Categories are implemented as an enum for consistency. In a production system, these could be user-defined.
3. **UTC dates**: All timestamps are stored in UTC.
4. **SQLite for simplicity**: SQLite is used as the default database. The SQLAlchemy ORM makes it trivial to switch to PostgreSQL by changing `DATABASE_URL`.
5. **Simplified authentication**: JWT-based auth without refresh tokens. Adequate for this scope; production would add refresh tokens, token revocation, and rate limiting.
6. **Admin self-service**: Admins create their own transactions. In a real system, admins might manage transactions for other users.

---

## Design Decisions

1. **FastAPI**: Chosen for automatic OpenAPI docs, async support, Pydantic integration, and modern Python typing.
2. **Layered architecture**: Routers → Services → Models separation keeps business logic testable and independent of HTTP concerns.
3. **Dependency injection for RBAC**: `require_role()` returns a FastAPI dependency, making role checks declarative and composable.
4. **Pydantic v2 validators**: Field-level validation (e.g., positive amounts, rounding) ensures data integrity at the API boundary.
5. **Test isolation**: Each test uses a fresh database via `setup_db` fixture, ensuring no test pollution.
6. **Export module**: Demonstrates practical data output beyond CRUD — useful for real dashboard integrations.
