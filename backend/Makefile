.PHONY: install dev migrate test build

install:
	pip install -e shared/
	pip install -r services/core/requirements.txt
	pip install pytest pytest-asyncio faker httpx

dev:
	docker-compose up -d postgres redis

migrate:
	cd migrations && alembic upgrade head

test:
	pytest tests/unit/ -v

build:
	docker-compose build
