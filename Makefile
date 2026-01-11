# Makefile für GSMartsol Plattform

.PHONY: help build up down restart logs test migrate createsuperuser shell clean

help:
	@echo "GSMartsol Plattform - Verfügbare Befehle:"
	@echo "  make build          - Docker Images bauen"
	@echo "  make up             - Container starten"
	@echo "  make down           - Container stoppen"
	@echo "  make restart        - Container neu starten"
	@echo "  make logs           - Container-Logs anzeigen"
	@echo "  make test           - Alle Tests ausführen"
	@echo "  make migrate        - Datenbank-Migrationen ausführen"
	@echo "  make createsuperuser - Superuser erstellen"
	@echo "  make shell          - Django Shell öffnen"
	@echo "  make clean          - Container und Volumes entfernen"

build:
	docker compose build

up:
	docker compose up -d

down:
	docker compose down

restart: down up

logs:
	docker compose logs -f

test:
	docker compose exec web python manage.py test

migrate:
	docker compose exec web python manage.py migrate

createsuperuser:
	docker compose exec web python manage.py createsuperuser

shell:
	docker compose exec web python manage.py shell

clean:
	docker compose down -v
	docker system prune -f
