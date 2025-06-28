.PHONY: help build up down logs shell test clean prod-build prod-up prod-down

# Default target
help:
	@echo "Available commands:"
	@echo "  build      - Build the Docker images"
	@echo "  up         - Start the development environment"
	@echo "  down       - Stop the development environment"
	@echo "  logs       - Show logs from all services"
	@echo "  shell      - Open a shell in the web container"
	@echo "  test       - Run tests in the container"
	@echo "  clean      - Remove all containers, images, and volumes"
	@echo "  prod-build - Build production images"
	@echo "  prod-up    - Start production environment"
	@echo "  prod-down  - Stop production environment"

# Development commands
build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

shell:
	docker-compose exec web bash

test:
	docker-compose exec web python -m pytest

clean:
	docker-compose down -v --rmi all --remove-orphans
	docker system prune -f

# Production commands
prod-build:
	docker-compose -f docker-compose.prod.yml build

prod-up:
	docker-compose -f docker-compose.prod.yml up -d

prod-down:
	docker-compose -f docker-compose.prod.yml down

# Database commands
db-shell:
	docker-compose exec db psql -U postgres -d onchain_hub

db-backup:
	docker-compose exec db pg_dump -U postgres onchain_hub > backup_$(shell date +%Y%m%d_%H%M%S).sql

db-restore:
	@echo "Usage: make db-restore FILE=backup_file.sql"
	docker-compose exec -T db psql -U postgres -d onchain_hub < $(FILE)
