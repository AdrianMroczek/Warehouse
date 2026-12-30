# Warehouse Management System

A warehouse inventory application built with FastAPI and SQLite, with a small
web UI, role-based API access, order and stock-movement tracking, Docker
packaging, Jenkins pipelines and Playwright/pytest test automation.

The project is developed in phases as a learning and showcase project: backend
development, test automation and DevOps in one repository.

## Features

### Catalog and inventory

- Products with a unique name and a unique **SKU** (generated automatically
  when not provided), category, stock quantity and active/inactive state.
- Prices are stored as integer **grosze** (`price_grosze`) and exposed through
  the API as decimal strings such as `"799.99"`, so money calculations do not
  use binary floating point.
- Product creation and restocking, product editing (`PATCH`), deactivation
  instead of deletion, and a separate stock-adjustment operation that records
  a reason.
- Every stock change is recorded as a **stock movement**: initial stock,
  restock, adjustment, order and order cancellation, each with the quantity
  delta and the quantity after the change.
- CSV-based restocking with `scripts/restock.sh`.

### Orders

- Ordering decrements stock with an atomic conditional update, so parallel
  orders cannot oversell the available quantity.
- Each order stores its items with the unit price at the time of ordering;
  later price changes do not rewrite order history.
- Cancelling an order restores stock and records a compensating movement;
  cancelling twice is rejected with `409`.
- Authenticated customers can list and inspect their own orders, including
  product name, SKU, quantity, unit price and line total. Ordering as a guest
  is also possible; such orders have no owner and do not appear in any
  customer's order list.

### Users and access control

- Registration and login with bcrypt-hashed passwords and JWT bearer tokens
  (24-hour expiry).
- Three roles: `customer`, `employee` and `admin`.
- Employee/admin endpoints manage the catalog, orders and stock movements.
- Seed and reset are admin-only. Reset additionally requires
  `WAREHOUSE_ENABLE_RESET=true`; otherwise it returns `404`.
- The first admin account is bootstrapped from environment variables on
  startup (see Configuration).

### Web UI

- Server-rendered pages (Jinja2 + Bootstrap): catalog (`/`), login
  (`/login`), registration (`/register`) and My orders (`/my-orders`).
- Catalog filtering by name, category, maximum price and availability, SKU
  display and ordering from the table, as a guest or as a logged-in customer.
- Registration logs the new customer in automatically. The navbar shows the
  current user's email and role, links to My orders and offers logout.
- My orders shows the customer's orders with date, status and total, plus a
  details view with product name, SKU, quantity, unit price and line total.
- The JWT is stored in browser `localStorage` and sent as a bearer token.
  An expired or invalid token clears the session in the UI; ordering can
  then continue as a guest or after logging in again.
- Product and order data is inserted into the DOM as text, not HTML.

## Technology stack

| Area | Technology |
|---|---|
| Backend | Python 3.13, FastAPI 0.128, Uvicorn 0.40 |
| Database | SQLite via SQLModel 0.0.31 / SQLAlchemy 2.0.45 |
| Validation & config | Pydantic 2.12, pydantic-settings |
| Auth | bcrypt 5.1, PyJWT 2.15 (HS256) |
| Frontend | Jinja2 templates, Bootstrap 5, vanilla JavaScript (Fetch API) |
| Packaging | Docker (multi-stage, non-root user) |
| CI | Jenkins (deployment + acceptance tests), GitHub Actions (Ruff lint/format, sanity tests) |
| Tests | pytest, Playwright (Page Object Model), requests-based API client, pytest-html reports |

## Project structure

```
Warehouse/
├── .env.test                  # Tracked test configuration with dummy credentials
├── .github/workflows/
│   └── pr_checks.yml          # Ruff checks and sanity tests on pull requests
├── app/
│   ├── main_warehouse.py      # FastAPI application assembly and lifespan
│   ├── config.py              # Central pydantic-settings configuration
│   ├── database.py            # Engine, session dependency, table creation
│   ├── models.py              # SQLModel tables: Category, Product, Order,
│   │                          #   OrderItem, StockMovement, User
│   ├── schemas.py             # Request/response schemas and validation
│   ├── routers/               # admin, auth, client, employee, ui
│   ├── services/              # admin, auth, catalog, orders business logic
│   ├── helper_tools/          # money conversion, password/JWT security
│   ├── templates/             # Jinja2 pages: catalog, login, register,
│   │                          #   my orders
│   └── static/js/             # auth, filtering, ordering, login, register,
│                              #   my orders
├── tests/
│   ├── conftest.py            # Shared fixtures (API clients, admin login)
│   ├── pages/                 # Playwright page objects and API client
│   ├── sanity_tests/          # Seeding and UI smoke tests
│   └── BAT_tests/             # Basic Acceptance Tests: UI, API validation,
│                              #   orders/concurrency, auth/my orders,
│                              #   admin security
├── scripts/
│   ├── restock.sh             # CSV restocking through the API
│   ├── reset_env.sh           # Local log/database cleanup helper
│   └── dostawa.csv            # Sample delivery data
├── deployment_jenkinsfile     # Build, run and downstream-test pipeline
├── tests_jenkinsfile          # Basic Acceptance Tests pipeline
├── Dockerfile
├── ruff.toml / ruff.ci.toml
└── requirements.txt
```

## Configuration

Settings are loaded by `app/config.py` from the file named by
`WAREHOUSE_ENV_FILE` (default `.env`). Process environment variables take
precedence over the file.

| Setting | Purpose | Default |
|---|---|---|
| `WAREHOUSE_DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./db/stocks.db` |
| `WAREHOUSE_BASE_URL` | Base URL used by tests and scripts | `http://127.0.0.1:8000` |
| `WAREHOUSE_ENABLE_RESET` | Enables `DELETE /api/reset` | `false` |
| `WAREHOUSE_SECRET_KEY` | JWT signing key | random per process if unset |
| `WAREHOUSE_ADMIN_EMAIL` | Bootstrap admin email | unset |
| `WAREHOUSE_ADMIN_PASSWORD` | Bootstrap admin password | unset |

Create a local `.env` (ignored by Git, never commit it):

```env
WAREHOUSE_ENABLE_RESET=true
WAREHOUSE_BASE_URL=http://127.0.0.1:8000
WAREHOUSE_DATABASE_URL=sqlite:///./db/stocks.db
WAREHOUSE_SECRET_KEY=replace-with-a-long-random-value
WAREHOUSE_ADMIN_EMAIL=admin@example.com
WAREHOUSE_ADMIN_PASSWORD=replace-with-a-strong-password
```

Notes:

- Set `WAREHOUSE_SECRET_KEY` explicitly. Without it a random key is generated
  on every start and previously issued tokens stop working after a restart.
- If both admin variables are set, an admin account is created on startup
  when it does not exist yet. Changing the password variable later does not
  change the stored password.
- Enable reset only where deleting catalog, order, movement and customer
  account data is acceptable. Reset preserves admin accounts.
- `.env.test` is the tracked test-environment configuration. It contains
  dummy test credentials, uses its own database file (`stocks_test.db`) and
  enables reset. Both environments use port 8000, so only one of them runs
  at a time on the same host.

## Running locally

Prerequisites: Python 3.13+ and, for `scripts/restock.sh` on Windows, Git Bash.

```bash
git clone https://github.com/AdrianMroczek/Warehouse.git
cd Warehouse
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
mkdir -p db
WAREHOUSE_ENV_FILE=.env uvicorn app.main_warehouse:app --reload
```

On Windows PowerShell:

```powershell
$env:WAREHOUSE_ENV_FILE = ".env"
python -m uvicorn app.main_warehouse:app --reload
```

The UI is at `http://127.0.0.1:8000/`, interactive API documentation at
`http://127.0.0.1:8000/docs`.

Seed sample data (admin token required):

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"admin@example.com","password":"replace-with-a-strong-password"}' \
  | python -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')

curl -X POST http://127.0.0.1:8000/api/seed \
  -H "Authorization: Bearer $TOKEN"
```

## Running with Docker

```bash
docker build -t warehouse-app .
docker run --name warehouse-local -p 8000:8000 \
  --env-file .env -e WAREHOUSE_ENV_FILE=.env warehouse-app
```

The image runs as a non-root user and creates `/app/db` for the SQLite file.
The database lives in the container filesystem unless you mount a volume, for
example `-v warehouse-db:/app/db`.

## API overview

Authentication is a JWT bearer token: `Authorization: Bearer <token>`.

| Method | Path | Access | Description |
|---|---|---|---|
| `GET` | `/` | public | Catalog web page |
| `GET` | `/login` | public | Login web page |
| `GET` | `/register` | public | Registration web page |
| `GET` | `/my-orders` | public page, data requires login | My orders web page |
| `GET` | `/api/products` | public | List products; filters: `category_id`, `name`, `max_price`, `status` (`in_stock`/`out_of_stock`), `include_inactive` |
| `GET` | `/api/categories` | public | List categories |
| `POST` | `/api/auth/register` | public | Register a customer account |
| `POST` | `/api/auth/login` | public | Log in, returns a bearer token |
| `GET` | `/api/auth/me` | authenticated | Current user |
| `POST` | `/api/products/{product_id}/order?order_quantity=N` | guest or authenticated | Place an order |
| `GET` | `/api/my/orders` | authenticated | Own orders |
| `GET` | `/api/my/orders/{order_id}` | authenticated | Own order by ID |
| `POST` | `/api/employee/products` | employee, admin | Create a product or restock an existing one by name |
| `PATCH` | `/api/employee/products/{product_id}` | employee, admin | Edit name, SKU, price, category or active state |
| `POST` | `/api/employee/products/{product_id}/adjust-stock` | employee, admin | Stock correction with a reason |
| `POST` | `/api/employee/categories` | employee, admin | Create a category |
| `GET` | `/api/orders` | employee, admin | All orders |
| `GET` | `/api/orders/{order_id}` | employee, admin | Order by ID |
| `POST` | `/api/orders/{order_id}/cancel` | employee, admin | Cancel an order and restore stock |
| `GET` | `/api/stock-movements` | employee, admin | Stock movements; filters: `product_id`, `movement_type` |
| `DELETE` | `/api/employee/products/{product_id}` | admin | Delete a product without order/movement history (`409` when history exists) |
| `DELETE` | `/api/employee/categories/{category_id}` | admin | Delete an empty category (`409` when it contains products) |
| `DELETE` | `/api/orders/{order_id}` | admin | Delete an order with its items and movements; does not restore stock |
| `DELETE` | `/api/stock-movements/{movement_id}` | admin | Delete a single stock movement |
| `DELETE` | `/api/admin/users/{user_id}` | admin | Delete a non-admin user without orders |
| `POST` | `/api/seed` | admin | Seed sample catalog data (skipped when not empty) |
| `DELETE` | `/api/reset` | admin | Delete catalog, orders, movements and non-admin users (requires reset enabled) |

Example product creation:

```bash
curl -X POST http://127.0.0.1:8000/api/employee/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Logitech Lift","price":"249.99","quantity":150,
       "category_name":"Myszy","sku":"MYS_LOG_LIFT"}'
```

Prices are accepted and returned as decimal strings with two decimal places.
`sku` is optional on creation; when omitted, one is generated.

## Database schema

- **Category** — `id`, unique `name`.
- **Product** — `id`, unique `name`, unique `sku`, `price_grosze`,
  `quantity`, `is_active`, `category_id`.
- **Order** — `id`, `status` (`created`/`completed`/`cancelled`),
  `total_amount_grosze`, `created_at`, optional `user_id`.
- **OrderItem** — `id`, `order_id`, `product_id`, `quantity`,
  `unit_price_grosze` (price snapshot). The API also exposes the product's
  current name and SKU for display in order details.
- **StockMovement** — `id`, `product_id`, optional `order_id`,
  `movement_type`, `quantity_delta`, `quantity_after`, `reason`,
  `created_at`.
- **User** — `id`, unique `email`, `password_hash`, `role`
  (`customer`/`employee`/`admin`), `is_active`, `created_at`.

Tables are created on startup with SQLModel `create_all`. There are no
database migrations yet, so a schema change requires a fresh database.

## Scripts

### `scripts/restock.sh`

Restocks inventory from a CSV file through the employee API:

```bash
WAREHOUSE_API_TOKEN=$TOKEN ./scripts/restock.sh scripts/dostawa.csv \
  http://127.0.0.1:8000/api/employee/products
```

CSV columns: `Name,Price,Quantity,Category,SKU` (SKU may be empty). New
products are created; existing products (matched by name) have their quantity
adjusted by the CSV amount — negative values lower stock — and their price
and category updated. The script stops on the first failed request and logs
to `restock_log.txt` in the working directory.

### `scripts/reset_env.sh`

Interactive local cleanup helper: removes a restock log and a database file
from `db/`, then waits for Enter.

```bash
./scripts/reset_env.sh [log_file] [database_file]
```

## Testing

Tests run against a live server. The API client fixture logs in with
`WAREHOUSE_ADMIN_EMAIL` / `WAREHOUSE_ADMIN_PASSWORD` when they are set, so
start the server and pytest with the same environment:

```bash
WAREHOUSE_ENV_FILE=.env uvicorn app.main_warehouse:app --host 127.0.0.1 --port 8000
# in a second terminal:
WAREHOUSE_ENV_FILE=.env python -m pytest tests/BAT_tests/test_API_validation.py
WAREHOUSE_ENV_FILE=.env python -m pytest tests/BAT_tests/test_API_orders_and_concurrency.py
```

> **Warning:** the acceptance tests create, order and cancel real data through
> the API and expect a clean database. Do not run them against a database you
> want to keep. Reset first (admin token, reset enabled) and load the CSV
> fixture the same way the Jenkins test job does.

Test suites:

- `tests/sanity_tests/` — seeding and UI smoke tests, run in order:
  `test_seeding.py` first, then `test_UI_sanity.py`.
- `tests/BAT_tests/test_UI_functions_and_values.py` — Playwright UI filtering,
  values and ordering.
- `tests/BAT_tests/test_API_validation.py` — input validation and filtering.
- `tests/BAT_tests/test_API_orders_and_concurrency.py` — price snapshots,
  cancellation, concurrent orders without overselling, transaction rollback
  and grosze price precision.
- `tests/BAT_tests/test_auth_and_my_orders.py` — registration with automatic
  login, duplicate email, empty order list, logout, wrong password, ordering
  as a logged-in customer, order details, guest ordering and isolation
  between customers' orders. The tests run in order against shared state.
- `tests/BAT_tests/test_admin_delete_endpoints.py` — admin-only delete
  endpoints for products, categories, orders, stock movements and users,
  including `409` history guards and the full E2E cleanup order.
- `tests/BAT_tests/test_admin_security.py` — guest seed/reset are rejected
  with `401`, and reset returns `404` when disabled. Run it against a server
  started with `WAREHOUSE_ENABLE_RESET=false`; it is not part of the Jenkins
  acceptance job.

UI tests need Playwright's browser: `python -m playwright install chromium`.

## CI/CD

### GitHub Actions

`.github/workflows/pr_checks.yml` runs on pull requests and on manual
dispatch. It runs Ruff lint and format checks, and a sanity job that loads
`.env.test`, starts the application on the runner, installs Playwright
Chromium and runs the seeding and UI sanity tests against it, uploading the
reports as artifacts.

### Jenkins

Two connected jobs, intended for Jenkins running in a Linux container with
access to the Docker daemon:

- `Warehouse_Deployment` (`deployment_jenkinsfile`) builds the image, starts
  the container for the selected `ENV_FILE` and waits for `/api/products`.
  With `.env` that is all it does: deployment only. With `.env.test` it
  additionally runs the sanity tests, triggers the acceptance job,
  propagates its result. The environment is left running afterwards
  for manual testing; no job removes it.
- `Warehouse_BAT_Tests` (`tests_jenkinsfile`) runs only against the test
  environment. It resolves the application container address, logs in as the
  test admin, resets the test database, loads `scripts/dostawa.csv`, runs
  the UI, API and auth/my-orders acceptance suites and publishes a
  pytest-html report for each suite. The environment and its data are left
  in place afterwards for manual testing.

Jenkins reads environment files from **Secret file** credentials, selected by
`ENV_FILE`: `warehouse-production-env` for `.env` and `warehouse-test-env`
for `.env.test`. Upload a copy of each file under its credential ID and keep
the test credential in sync with the tracked `.env.test`.

Deployment removes only a previous container with the same name and the
`com.warehouse.owner=warehouse-jenkins` label; containers also carry
environment and build-number labels. A foreign container is never removed.

> **Warning:** both environments publish host port 8000, so only one can run
> at a time. If the other environment's container is still running, stop or
> remove it before deploying, otherwise the new container cannot bind the
> port. The acceptance tests reset and restock the test database; they never
> run against `.env`.

## Current limitations

- No database migrations: schema changes require recreating the database.
- No user/role management API yet: registration creates customers and the
  bootstrap creates one admin; employee accounts cannot be created through
  the API.
- Guest ordering is allowed and produces orders without an owner.
- The web UI stores the JWT in `localStorage` and loads Bootstrap from a CDN;
  both are acceptable for this showcase, not a production hardening model.
- Order details show the product's current name and SKU; only the unit price
  is stored as an order-time snapshot.
- The acceptance tests assume a clean database and are not idempotent against
  a database that already contains their test data.

## License

This project is provided as-is for educational purposes.

## Author

Adrian Mroczek
