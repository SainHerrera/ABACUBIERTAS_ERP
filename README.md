# Abacubiertas ERP - Backend

FastAPI backend with hexagonal architecture, MySQL, JWT authentication, and Docker. Based on the official Abacubiertas ERP database schema.

## Prerequisites

- Docker
- Docker Compose

## Quick Start with Docker

### 1. Clone the repository

```bash
git clone <repository-url>
cd backend-abacubiertas-erp
```

### 2. Configure environment variables

Copy the example env file and adjust if needed:

```bash
cp .env.example .env
```

**Important:** Change `JWT_SECRET_KEY` to a strong random string in production.

Default values work out of the box for Docker Compose:
- Database: `mysql://root:root@db:3306/abacubiertas_erp`
- API Port: `8000`
- MySQL Port: `3306`

### 3. Build and start the containers

```bash
docker compose up -d --build
```

This starts two services:
- **api**: FastAPI backend on `http://localhost:8000` (runs Alembic migrations automatically on startup)
- **db**: MySQL 8.0 on `localhost:3306` (runs `database/abacubiertas_erp.sql` on first creation)

### 4. Verify the services

Check health endpoint:
```bash
curl http://localhost:8000/api/v1/health
```

Expected response:
```json
{
  "status": "ok",
  "version": "0.1.0",
  "database": "connected"
}
```

### 5. API Documentation

Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)

ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## Authentication Flow

### Register a user

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@abacubiertas.com", "password": "admin1234", "nombre": "Administrador", "rol": "admin"}'
```

Available roles: `admin`, `ventas`, `compras`

### Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@abacubiertas.com", "password": "admin1234"}'
```

Response:
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer"
}
```

### Use access token on protected endpoints

```bash
curl http://localhost:8000/api/v1/auth/users \
  -H "Authorization: Bearer eyJ..."
```

### Refresh token

```bash
curl -X POST http://localhost:8000/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "eyJ..."}'
```

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/v1/auth/register` | No | Register new user |
| POST | `/api/v1/auth/login` | No | Login, get tokens |
| POST | `/api/v1/auth/refresh` | No | Refresh access token |
| GET | `/api/v1/auth/users` | Admin | List all users |
| GET | `/api/v1/auth/users/{id}` | Admin | Get user by ID |
| PUT | `/api/v1/auth/users/{id}` | Admin | Update user |
| DELETE | `/api/v1/auth/users/{id}` | Admin | Deactivate user |
| GET | `/api/v1/health` | No | Health check |
| GET | `/api/v1/health/detail` | No | Detailed health check |

## Roles

| Domain Role | SQL Value | Description |
|-------------|-----------|-------------|
| `admin` | `admin` / `gerencia` | Full access, manage users |
| `ventas` | `ventas` | Sales module access |
| `compras` | `compras` / `bodega` | Inventory and purchasing access |

## Database Schema

The project uses the official Abacubiertas ERP schema (`database/abacubiertas_erp.sql`) with 10 tables:

| Table | Description | Status |
|-------|-------------|--------|
| `usuario` | System users with auth | Implemented |
| `cliente` | Clients/Customers | Schema ready |
| `proveedor` | Suppliers | Schema ready |
| `producto` | Products/Inventory | Schema ready |
| `cotizacion` | Sales quotes | Schema ready |
| `detalle_cotizacion` | Quote line items | Schema ready |
| `orden_venta` | Sales orders | Schema ready |
| `orden_compra` | Purchase orders | Schema ready |
| `detalle_orden_compra` | Purchase order line items | Schema ready |
| `movimiento_inventario` | Inventory movements | Schema ready |
| `reporte` | Reports | Schema ready |

The SQL file includes:
- All table definitions with foreign keys
- Indexes for performance
- Trigger `trg_actualizar_stock` for automatic stock updates on inventory movements

## Postman Collection

Import `postman/Abacubiertas_ERP.postman_collection.json` into Postman to test all endpoints.

Features:
- **Variables**: `base_url` (default `http://localhost:8000/api/v1`) and `access_token`
- **Auto-save token**: Login request automatically stores the access token after successful authentication
- **Pre-filled examples**: Request bodies ready to use for all endpoints

## Common Docker Commands

### View logs
```bash
docker compose logs -f api
docker compose logs -f db
```

### Stop containers
```bash
docker compose down
```

### Stop and remove volumes (resets database)
```bash
docker compose down -v
```

### Restart a specific service
```bash
docker compose restart api
```

### Rebuild after code changes
```bash
docker compose up -d --build
```

### Run migrations manually
```bash
docker compose run --rm api alembic upgrade head
```

### Create a new migration
```bash
docker compose run --rm api alembic revision -m "description"
```

### Run tests inside container
```bash
docker compose run --rm api pytest
```

### Access MySQL shell
```bash
docker compose exec db mysql -u root -p abacubiertas_erp
```

## Project Structure

```
backend-abacubiertas-erp/
├── app/
│   ├── core/              # Config, security (JWT, bcrypt), exceptions
│   ├── domain/            # Entities, ports (interfaces), value objects (Role)
│   ├── application/       # Use cases (AuthService)
│   ├── infrastructure/    # Database, SQLAlchemy models, repository impl
│   └── adapters/          # API routes, schemas, dependencies, endpoints
├── database/              # SQL schema files
│   └── abacubiertas_erp.sql
├── alembic/               # Database migrations
│   ├── versions/          # Migration files
│   ├── env.py             # Alembic async config
│   └── script.py.mako     # Migration template
├── postman/               # Postman collection
│   └── Abacubiertas_ERP.postman_collection.json
├── tests/                 # Test suite
├── Dockerfile             # Multi-stage Docker build
├── docker-compose.yml     # Backend + MySQL services
├── entrypoint.sh          # Migrate + start
└── requirements.txt       # Python dependencies
```

## Architecture

Hexagonal (Ports & Adapters) pattern:

- **Domain**: Pure business logic, no dependencies on external frameworks
- **Application**: Orchestration of domain objects to fulfill use cases
- **Infrastructure**: Database connections, repository implementations
- **Adapters**: HTTP API (FastAPI), Pydantic schemas, external integrations

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_NAME` | Application name | Abacubiertas ERP |
| `APP_VERSION` | Application version | 0.1.0 |
| `DEBUG` | Debug mode | false |
| `DATABASE_URL` | MySQL connection string | mysql+aiomysql://root:root@db:3306/abacubiertas_erp |
| `DATABASE_ECHO` | Log SQL queries | false |
| `API_V1_PREFIX` | API base path | /api/v1 |
| `JWT_SECRET_KEY` | Secret for JWT signing | change-me-in-production |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime | 30 |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token lifetime | 7 |
| `MYSQL_ROOT_PASSWORD` | MySQL root password | root |
| `MYSQL_DATABASE` | Database name | abacubiertas_erp |
| `MYSQL_USER` | MySQL user | abacubiertas |
| `MYSQL_PASSWORD` | MySQL user password | abacubiertas |

## Local Development (without Docker)

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment:
```bash
cp .env.example .env
```

4. Run with uvicorn:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

5. Run migrations:
```bash
alembic upgrade head
```

docker compose up -d --build