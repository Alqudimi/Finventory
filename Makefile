# Finventory - Makefile
# Developer: Abdulaziz Alqudimi
# Company: Alqudimi Technology

.PHONY: help build up down logs shell test clean backup restore

help:
	@echo "Finventory - Available Commands:"
	@echo "  make build          - Build Docker images"
	@echo "  make up             - Start development environment"
	@echo "  make down           - Stop all containers"
	@echo "  make logs           - View application logs"
	@echo "  make shell          - Access application shell"
	@echo "  make test           - Run tests"
	@echo "  make clean          - Clean up containers and volumes"
	@echo "  make backup         - Backup database"
	@echo "  make restore        - Restore database from backup"
	@echo "  make prod-build     - Build production images"
	@echo "  make prod-up        - Start production environment"
	@echo "  make prod-down      - Stop production environment"

# Development commands
build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Finventory is running at http://localhost:5000"

down:
	docker-compose down

logs:
	docker-compose logs -f app

shell:
	docker-compose exec app /bin/bash

test:
	docker-compose exec app pytest

clean:
	docker-compose down -v
	docker system prune -f

# Production commands
prod-build:
	docker-compose -f docker-compose.production.yml build

prod-up:
	docker-compose -f docker-compose.production.yml up -d
	@echo "Finventory production is running"

prod-down:
	docker-compose -f docker-compose.production.yml down

prod-logs:
	docker-compose -f docker-compose.production.yml logs -f

# Database commands
backup:
	@mkdir -p backups
	docker-compose exec -T db pg_dump -U finventory_user finventory > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "Backup created in backups/"

restore:
	@read -p "Enter backup file name: " backup; \
	docker-compose exec -T db psql -U finventory_user finventory < backups/$$backup

# SSL certificate setup (Let's Encrypt)
ssl-init:
	@echo "Setting up SSL certificates with Let's Encrypt..."
	@read -p "Enter your domain name: " domain; \
	docker run -it --rm -v ./nginx/ssl:/etc/letsencrypt \
		-v ./nginx/certbot:/var/www/certbot \
		certbot/certbot certonly --webroot \
		--webroot-path=/var/www/certbot \
		-d $$domain --email eng7mi@gmail.com --agree-tos

ssl-renew:
	docker run -it --rm -v ./nginx/ssl:/etc/letsencrypt \
		-v ./nginx/certbot:/var/www/certbot \
		certbot/certbot renew
