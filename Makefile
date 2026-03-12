# Dumpling AI v2.0 - Makefile Commands

.PHONY: help build up down logs test lint format

help:
	@echo "Available commands:"
	@echo "  make build     - Build Docker images"
	@echo "  make up        - Start all services"
	@echo "  make down      - Stop all services"
	@echo "  make logs      - View logs"
	@echo "  make test      - Run tests"
	@echo "  make lint      - Run linting"
	@echo "  make format    - Format code"
	@echo "  make migrate   - Run database migrations"
	@echo "  make shell     - Open app shell"

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f app

test:
	docker-compose exec app pytest -v

lint:
	docker-compose exec app flake8 app/

format:
	docker-compose exec app black app/ && docker-compose exec app isort app/

migrate:
	docker-compose exec db psql -U postgres -d dumpling -f /docker-entrypoint-initdb.d/01-schema.sql

shell:
	docker-compose exec app bash

seed:
	docker-compose exec app python -c "from app.tasks import celery_app; print(celery_app.send_task('app.tasks.test_task'))"