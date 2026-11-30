PYTHON ?= python
PIP ?= $(PYTHON) -m pip
API_DIR := backend

.PHONY: install lint format typecheck test test-cov infra-up infra-down migrate api worker web

install:
	$(PIP) install -e ".[dev]"

lint:
	$(PYTHON) -m ruff check backend migrations scripts

format:
	$(PYTHON) -m ruff format backend migrations scripts

typecheck:
	$(PYTHON) -m mypy

test:
	$(PYTHON) -m pytest

test-cov:
	$(PYTHON) -m pytest --cov=app --cov-report=term-missing

infra-up:
	docker compose up -d

infra-down:
	docker compose down

migrate:
	$(PYTHON) -m alembic upgrade head

api:
	$(PYTHON) -m uvicorn app.main:app --app-dir $(API_DIR) --reload --port 8000

worker:
	$(PYTHON) -m celery -A app.workers.celery_app.celery_app worker --loglevel=INFO --pool=solo
