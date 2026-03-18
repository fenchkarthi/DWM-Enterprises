.PHONY: setup dev dev-backend dev-frontend test build up down logs clean \
        migrate migrate-create seed lint type-check health

# ── SETUP ────────────────────────────────────────────────
# First-time local environment setup
setup:
	./infrastructure/scripts/setup_local.sh

# ── DEVELOPMENT ──────────────────────────────────────────
# Start everything (backend + frontend)
dev:
	$(MAKE) dev-backend &
	$(MAKE) dev-frontend

dev-backend:
	docker-compose -f infrastructure/docker/docker-compose.yml up postgres redis -d
	uvicorn backend.gateway.main:app --reload --port 8000 &
	uvicorn backend.services.core.main:app --reload --port 8001 &
	uvicorn backend.services.standards.main:app --reload --port 8002 &
	uvicorn backend.services.operations.main:app --reload --port 8003 &
	uvicorn backend.services.governance.main:app --reload --port 8004

dev-frontend:
	cd frontend && npm run dev

# ── MIGRATIONS ───────────────────────────────────────────
migrate:
	cd backend && alembic -c migrations/alembic.ini upgrade head

migrate-create:
	cd backend && alembic -c migrations/alembic.ini revision --autogenerate -m "$(MSG)"

seed:
	cd backend && python -m migrations.seed

# ── TESTING ──────────────────────────────────────────────
test:
	$(MAKE) test-backend
	$(MAKE) test-frontend

test-backend:
	cd backend && pytest tests/ -v --asyncio-mode=auto --tb=short

test-unit:
	cd backend && pytest tests/unit/ -v --asyncio-mode=auto

test-integration:
	docker-compose -f infrastructure/docker/docker-compose.yml up postgres redis -d
	cd backend && pytest tests/integration/ -v --asyncio-mode=auto

test-frontend:
	cd frontend && npm test -- --watchAll=false

# ── DOCKER ───────────────────────────────────────────────
build:
	docker-compose -f infrastructure/docker/docker-compose.yml build

up:
	docker-compose -f infrastructure/docker/docker-compose.yml up -d

down:
	docker-compose -f infrastructure/docker/docker-compose.yml down

logs:
	docker-compose -f infrastructure/docker/docker-compose.yml logs -f --tail=50

# ── UTILITIES ────────────────────────────────────────────
lint:
	cd backend && ruff check . && cd ../frontend && npm run lint

type-check:
	cd backend && mypy shared/dwm_shared/ && cd ../frontend && npm run type-check

health:
	@for port in 8000 8001 8002 8003 8004; do \
		echo "Port $$port:" && curl -s http://localhost:$$port/health | python -m json.tool; \
	done

clean:
	docker-compose -f infrastructure/docker/docker-compose.yml down -v
	find . -type d -name __pycache__ | xargs rm -rf
	find . -name "*.pyc" -delete
	cd frontend && rm -rf node_modules dist
