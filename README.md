# 📦 Warehouse Management System

A comprehensive warehouse inventory management application built with Python and DevOps technologies. This project demonstrates a journey from backend development through containerization to cloud orchestration.

## 🎯 Project Overview

The Warehouse Management System is a multi-phase learning project that implements a complete inventory management solution. It features a FastAPI backend with SQLite database, an interactive web interface, automation scripts, and Kubernetes deployments.

## ✨ Features

### Core Functionality
- **Product Management** - Create, update, and manage products and categories
- **Inventory Control** - Track stock quantities with real-time updates
- **Order Processing** - Handle customer orders with stock validation
- **Multi-role Support** - Separate endpoints for Admin, Client, and Employee roles

### Admin Features
- Database seeding with exemplary data
- Full CRUD operations on products and categories

### Client Features
- Browse available products
- Place orders with automatic stock deduction
- Real-time stock availability checking

### Employee Features
- Add and update product information
- Manage inventory quantities
- Create and manage product categories

## 🛠️ Technology Stack

### Backend
- **FastAPI** (0.128.0) - Modern Python web framework
- **Uvicorn** (0.40.0) - ASGI server
- **SQLModel** (0.0.31) - SQL database ORM with type validation
- **SQLAlchemy** (2.0.45) - SQL toolkit

### Frontend
- **Jinja2** (3.1.6) - Template engine
- **HTML5 & Bootstrap 5** - UI styling
- **JavaScript (Fetch API)** - Asynchronous frontend operations

### Database
- **SQLite** - Lightweight relational database

### Utilities
- **Pydantic** (2.12.5) - Data validation
- **Pydantic Settings** (2.12.0) - Configuration management
- **Python Multipart** (0.0.21) - Form data handling

### Deployment & Orchestration
- **Docker** - Application containerization
- **Kubernetes** - Container orchestration (YAML manifests included)

### Testing
- **Playwright** (1.58.0) - Browser automation
- **Pytest Playwright** (0.7.2) - Testing framework
- **Pytest HTML** (4.2.0) - Test reporting

## 📁 Project Structure

```
Warehouse/
├── .env.test                # Test-environment configuration
├── .github/
│   └── workflows/
│       └── pr_checks.yml    # Ruff lint and format checks
├── app/
│   ├── config.py            # Central Pydantic settings
│   ├── main_warehouse.py    # FastAPI application & endpoints
│   ├── database.py          # SQLModel definitions & database setup
│   ├── templates/           # Jinja2 HTML templates
│   └── static/              # CSS, JavaScript, assets
├── tests/
│   ├── conftest.py          # Shared Pytest configuration
│   ├── pages/               # Playwright page objects and API endpoints
│   ├── sanity_tests/        # Deployment smoke tests
│   └── final_tests/         # UI and API regression tests
├── scripts/
│   ├── restock.sh           # CSV-based inventory restocking automation
│   ├── reset_env.sh         # Environment cleanup script
│   └── dostawa.csv          # Sample inventory data
├── k8s/
│   ├── app-deploy.yaml      # Kubernetes Deployment & Service
│   └── db-deploy.yaml       # Persistent Volume for database
├── deployment_jenkinsfile   # Container deployment pipeline
├── tests_jenkinsfile        # Downstream test pipeline
├── Dockerfile               # Multi-stage Docker image
├── ruff.toml                # Default Ruff configuration
├── ruff.ci.toml             # CI Ruff configuration
└── requirements.txt         # Python dependencies
```

## 🚀 Getting Started

### Prerequisites
- Python 3.13+
- Docker & Docker Compose (optional, for containerization)
- kubectl & Minikube/Kind (optional, for Kubernetes)
- Git Bash on Windows (for `scripts/restock.sh`)

### Environment configuration

Application settings are loaded centrally by `app/config.py`. The default file is `.env`, and `WAREHOUSE_ENV_FILE` can select another file:

| Setting | `.env` | `.env.test` |
|---|---|---|
| `WAREHOUSE_BASE_URL` | `http://127.0.0.1:8000` | `http://127.0.0.1:8001` |
| `WAREHOUSE_DATABASE_URL` | `sqlite:///db/stocks.db` | `sqlite:///db/stocks-test.db` |
| `WAREHOUSE_ENABLE_RESET` | Environment-specific | `true` |

Create a local `.env` for normal application runs:

```env
WAREHOUSE_ENABLE_RESET=true
WAREHOUSE_BASE_URL=http://127.0.0.1:8000
WAREHOUSE_DATABASE_URL=sqlite:///db/stocks.db
```

`.env` is ignored by Git and must not be committed. `.env.test` is tracked and contains no production secrets. Reset must be enabled only in an environment where deleting database contents is acceptable. With `WAREHOUSE_ENABLE_RESET=false`, `DELETE /api/reset` returns `404`.

### Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/AdrianMroczek/Warehouse.git
   cd Warehouse
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**

   PowerShell:
   ```powershell
   $env:WAREHOUSE_ENV_FILE = ".env"
   python -m uvicorn app.main_warehouse:app --reload
   ```

   Bash:
   ```bash
   WAREHOUSE_ENV_FILE=.env uvicorn app.main_warehouse:app --reload
   ```

   The API will be available at `http://localhost:8000`

5. **Seed the database (Optional)**
   ```bash
   curl -X POST http://localhost:8000/api/seed
   ```

### Docker Setup

Build and run the application in Docker:

```bash
docker build -t warehouse-app .
docker run --name warehouse-local -p 8000:8000 --env-file .env \
  -e WAREHOUSE_ENV_FILE=.env warehouse-app
```

To run the isolated test environment, map the host port `8001` to the container port `8000`:

```bash
docker run --name warehouse-test -p 8001:8000 --env-file .env.test \
  -e WAREHOUSE_ENV_FILE=.env.test warehouse-app
```

### Kubernetes Deployment

Deploy to a Kubernetes cluster:

```bash
kubectl apply -f k8s/db-deploy.yaml
kubectl apply -f k8s/app-deploy.yaml
```

## 🔌 API Endpoints

### Admin Endpoints
- `POST /api/seed` - Seed database with sample data
- `DELETE /api/reset` - Delete all products and categories when reset is enabled

### Client Endpoints
- `POST /api/products/{product_id}/order` - Place an order for a product

### Employee Endpoints
- `POST /api/employee/products` - Add or update product information
- `POST /api/employee/categories` - Add a category
- `GET /api/products` - Retrieve products, with optional filters
- `GET /api/categories` - Retrieve categories

## 💾 Database Schema

### Category Model
- `id` (Primary Key)
- `name` (String, Unique, Indexed)
- `products` (Relationship to Product)

### Product Model
- `id` (Primary Key)
- `name` (String, Indexed)
- `price` (Float)
- `quantity` (Integer)
- `category_id` (Foreign Key)
- `category` (Relationship to Category)

## 🤖 Automation Scripts

### restock.sh
Automates inventory restocking from a CSV file:
```bash
./scripts/restock.sh [csv_file] [api_url]
```
- Reads product data from CSV
- Creates new items or updates existing ones
- Stops with an error when an HTTP request fails
- Logs all operations to `restock_log.txt`

### reset_env.sh
Cleans up the environment:
```bash
./scripts/reset_env.sh [log_file] [database_file]
```
- Removes database file
- Clears log files
- Useful for development/testing

## 🧪 Local testing

`tests/conftest.py` automatically selects `.env.test`, so pytest clients and UI tests use port `8001` without manually setting the URL. The server must still be started in the test environment:

```powershell
$env:WAREHOUSE_ENV_FILE = ".env.test"
python -m uvicorn app.main_warehouse:app --host 127.0.0.1 --port 8001
```

Run the deployment sanity tests in their required order:

```powershell
python -m pytest tests/sanity_tests/test_seeding.py
python -m pytest tests/sanity_tests/test_UI_sanity.py
```

The first file seeds the database; the UI file verifies the seeded state. Final tests use the CSV inventory and should be run from a clean database:

```powershell
Invoke-RestMethod -Method Delete http://127.0.0.1:8001/api/reset

Push-Location scripts
& "C:\Program Files\Git\bin\bash.exe" restock.sh dostawa.csv http://127.0.0.1:8001/api/employee/products
Pop-Location

python -m pytest tests/final_tests/test_UI_functions_and_values.py
python -m pytest tests/final_tests/test_API_validation.py

Invoke-RestMethod -Method Delete http://127.0.0.1:8001/api/reset
```

`test_admin_security.py` verifies the protected `404` behavior and should run against a server started with `WAREHOUSE_ENABLE_RESET=false`.

## 🔄 Jenkins pipelines

The repository defines two connected Jenkins jobs:

- `Warehouse_Deployment` uses `deployment_jenkinsfile`.
- `Warehouse_Tests` uses `tests_jenkinsfile`.

The Jenkinsfiles use Linux shell commands and are intended for Jenkins running in a
Linux container. The container must provide `git`, Docker CLI with Buildx, `curl`, `python3`,
`python3-venv`, Bash, and Playwright's Chromium system dependencies. The
Playwright browser cache must be writable by the `jenkins` user. Mount the Docker
daemon socket into the Jenkins container and ensure the `jenkins` user can access
it.

`Warehouse_Tests` should be triggered only by `Warehouse_Deployment`; disable a separate SCM, webhook, or upstream trigger for that job to avoid duplicate test runs.

### Production credential

Because `.env` is not stored in Git, add it to Jenkins as a **Secret file** credential:

1. Open **Manage Jenkins → Credentials**.
2. Add a **Secret file** credential.
3. Use the ID `warehouse-production-env`.
4. Upload the local `.env` file.

`.env.test` comes from the repository and does not require a credential.

### Pipeline flow

Run **Build with Parameters** on `Warehouse_Deployment` and select `ENV_FILE`:

- `.env`: Jenkins reads `warehouse-production-env`, maps the container to host port `8000`, and runs final tests.
- `.env.test`: Jenkins uses the tracked test file, maps the container to host port `8001`, and runs sanity plus final tests.

The deployment pipeline:

1. Builds an image tagged with the Jenkins build number.
2. Removes containers using `${CONTAINER_NAME}` and containers publishing `${HOST_PORT}`.
3. Starts the selected environment and waits until `/api/products` responds.
4. Runs sanity seed and UI tests for `.env.test`.
5. Starts `Warehouse_Tests`, waits for it, and propagates its result.
6. Publishes HTML reports and archives screenshots and artifacts.

Jenkins connects to the application through its container IP on the same Docker
network. The published host ports remain available for browser access outside
Jenkins.

The final-test job resets the selected database, loads `scripts/dostawa.csv`, and runs UI and API tests. In `post { always }`, the pipeline captures `docker-${BUILD_NUMBER}.log`; for `.env.test` it also resets the test database and removes the test container. The `.env` production container is kept running.

> **Warning:** Selecting `.env` makes the test job reset and restock the database configured by `.env`. Use `.env.test` for disposable test data.

## 📝 Development

The project serves as a comprehensive learning resource, progressing from:
- Backend development fundamentals
- Database design and ORM usage
- Frontend integration
- Linux shell scripting and automation
- Container technology
- Cloud orchestration with Kubernetes

## 📄 License

This project is provided as-is for educational purposes.

## 👤 Author

Adrian Mroczek

---
