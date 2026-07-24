.PHONY: help install dev test verify seed clean lint format

help:
	@echo "Python Cookie API - Development Commands"
	@echo "=========================================="
	@echo ""
	@echo "Setup:"
	@echo "  make install      Install dependencies"
	@echo "  make verify       Verify setup"
	@echo "  make seed         Create admin user"
	@echo ""
	@echo "Development:"
	@echo "  make dev          Run development server (port 8000)"
	@echo "  make dev-port     Run on custom port (PORT=8001)"
	@echo ""
	@echo "Testing:"
	@echo "  make test         Run all tests"
	@echo "  make test-verbose Run tests with verbose output"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean        Remove database and __pycache__"
	@echo "  make lint         Run code linter (flake8)"
	@echo "  make format       Format code with black"
	@echo ""
	@echo "Database:"
	@echo "  make db-shell     Open SQLite shell"
	@echo ""

install:
	pip install -r requirements.txt
	@echo "✓ Dependencies installed"

verify:
	python3 verify_setup.py

seed:
	python3 seed.py

migrate-fresh:
	docker compose down -v
	docker compose up -d
	@echo "⏳ Waiting for DB to be ready..."
	@sleep 3
	python3 seed.py
	@echo "✓ Fresh migration + seed done"

dev:
	uvicorn app.main:app --reload

dev-port:
	uvicorn app.main:app --reload --port $(PORT)

test:
	pytest

test-verbose:
	pytest -v --tb=short

clean:
	rm -f test.db
	docker compose down -v 2>/dev/null || true
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "✓ Cleaned database and cache"

lint:
	flake8 app tests --max-line-length=100 --exclude=__pycache__

format:
	black app tests --line-length=100

db-shell:
	sqlite3 test.db

.DEFAULT_GOAL := help
