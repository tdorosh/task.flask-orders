# Flask Shop API

Small e-commerce-like REST API built with Flask. The project supports JWT authentication, client profiles, product management, order placement, stock reservation, order cancellation, and cursor-based order pagination.

## Tech Stack

* Python 3.12
* Flask
* Flask-SQLAlchemy
* Flask-Migrate / Alembic
* PostgreSQL
* Marshmallow
* Flask-JWT-Extended
* uv
* Ruff
* Docker / Docker Compose

## Design Notes

* Users authenticate with JWT access and refresh tokens.
* Staff users can create clients and products.
* Regular users can become clients.
* Only clients can place and cancel their own orders.
* Product stock is reserved when an order is placed.
* Reserved stock is released when a new order is cancelled.
* Services do not commit or rollback transactions directly.
* Write endpoints manage transactions at the route level.
* Orders use cursor pagination by `id`.

## Project Structure

```text
app.py              app factory, blueprints, extensions
config.py           env-based config
extensions.py       db, ma, migrate, jwt

apps/auth           users, login/register, JWT helpers
apps/clients        client profiles
apps/products       products and stock reservation
apps/orders         orders, order items, order flow

repositories        DB queries
utils               shared helpers: errors, transactions, pagination, validators
commands            Flask CLI commands
tests               fixtures, builders, service/domain/route tests
```

## Quick Start

Create env files:

```bash
cp .env.example .env
cp .env.postgres.example .env.postgres
```

Build and start containers:

```bash
docker compose up --build -d
```

Apply migrations:

```bash
docker compose exec web uv run flask db upgrade
```

Run tests:

```bash
docker compose exec web uv run flask test
```

Keep the test database after running tests:

```bash
docker compose exec web uv run flask test --keepdb
```

Recreate the test database before running tests:

```bash
docker compose exec web uv run flask test --recreate-db
```

## CLI Commands

Create admin user:

```bash
docker compose exec web uv run flask createsuperuser
```

Create staff user:

```bash
docker compose exec web uv run flask createstaff
```

## Authentication

### Register

```bash
curl -X POST http://localhost:5000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

### Login

```bash
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

### Refresh Token

```bash
curl -X POST http://localhost:5000/api/v1/auth/refresh \
  -H "Authorization: Bearer <refresh_token>"
```

## API Overview

### Clients

```text
POST /api/v1/clients/          Staff only, create client profile for user
POST /api/v1/clients/become    Authenticated user creates own client profile
```

#### Create Client as Staff

```bash
curl -X POST http://localhost:5000/api/v1/clients/ \
  -H "Authorization: Bearer <staff_access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "name": "John Client",
    "phone": "+38099123456"
  }'
```

### Products

```text
POST /api/v1/products/         Staff only, create product
```

#### Create Product

```bash
curl -X POST http://localhost:5000/api/v1/products/ \
  -H "Authorization: Bearer <staff_access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Phone",
    "price": "100.00",
    "stock": 10
  }'
```

### Orders

```text
POST /api/v1/orders/calculate          Calculate order total
POST /api/v1/orders/                   Create order and reserve stock
POST /api/v1/orders/<id>/cancel        Cancel own new order
GET  /api/v1/orders/my                 List current client's orders
GET  /api/v1/orders/client/<client_id> Staff only, list client orders
```

#### Create Order

```bash
curl -X POST http://localhost:5000/api/v1/orders/ \
  -H "Authorization: Bearer <client_access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "items": [
      {
        "product_id": 1,
        "quantity": 2
      }
    ]
  }'
```

#### Get Client Orders as Staff

```bash
curl -X GET "http://localhost:5000/api/v1/orders/client/1?limit=10" \
  -H "Authorization: Bearer <staff_access_token>"
```

## Code Quality

Run Ruff checks:

```bash
docker compose exec web uv run ruff check .
```

Automatically fix issues where possible:

```bash
docker compose exec web uv run ruff check . --fix
```

Format code:

```bash
docker compose exec web uv run ruff format .
```