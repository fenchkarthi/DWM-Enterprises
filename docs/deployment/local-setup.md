# Local Development Setup

## Prerequisites
- Docker Desktop (for PostgreSQL + Redis)
- Python 3.12
- Node.js 20+
- Git

## Quick Start (One Command)
```bash
make setup
```

This runs `infrastructure/scripts/setup_local.sh` which:
1. Checks all dependencies are installed
2. Copies `.env.example` → `.env`
3. Installs Python shared library (`dwm_shared`)
4. Installs all backend service dependencies
5. Installs frontend npm dependencies
6. Starts PostgreSQL + Redis via Docker
7. Runs all Alembic migrations
8. Seeds demo data

## Starting Development Servers

### All services at once:
```bash
make dev
```

### Backend only:
```bash
make dev-backend
```
Starts: PostgreSQL + Redis (Docker) + all 5 FastAPI services

### Frontend only:
```bash
make dev-frontend
```
Starts: Vite dev server at http://localhost:5173

## Service URLs
| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| API Gateway | http://localhost:8000 |
| Core Service | http://localhost:8001 |
| Standards Service | http://localhost:8002 |
| Operations Service | http://localhost:8003 |
| Governance Service | http://localhost:8004 |

## Default Demo Login
```
Email: admin@demo.com
Password: Admin@123
```

## Database Operations

### Run migrations:
```bash
make migrate
```

### Create a new migration:
```bash
make migrate-create MSG="add_sop_attachments_table"
```

### Seed demo data:
```bash
make seed
```

## Running Tests
```bash
make test          # All tests
make test-unit     # Unit tests only (fast)
make test-integration  # Integration tests (needs running PostgreSQL)
make test-frontend # Frontend tests
```

## Useful Commands
```bash
make health       # Check all service health endpoints
make lint         # Run ruff + eslint
make type-check   # Run mypy + tsc
make logs         # Tail Docker logs
make clean        # Reset everything (removes volumes)
```

## Common Issues

### Port conflicts
If a port is already in use, stop the conflicting process or change the port in `.env`.

### Migration failures
```bash
make down && make clean && make setup
```

### Frontend module not found
```bash
cd frontend && rm -rf node_modules && npm install
```
