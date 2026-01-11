#!/bin/bash
# Setup-Skript für Sprint 1

set -e

echo "=== GSMartsol Sprint 1 Setup ==="

# Prüfe ob .env existiert
if [ ! -f .env ]; then
    echo "Erstelle .env-Datei aus env.example..."
    cp env.example .env
    echo "⚠️  Bitte bearbeite .env-Datei mit deinen Werten!"
fi

# Baue Docker Images
echo ""
echo "Baue Docker Images..."
docker compose build

# Starte Container
echo ""
echo "Starte Container..."
docker compose up -d

# Warte auf Datenbank
echo ""
echo "Warte auf Datenbank..."
sleep 5

# Erstelle Migrationen
echo ""
echo "Erstelle Datenbank-Migrationen..."
docker compose exec -T web python manage.py makemigrations

# Führe Migrationen aus
echo ""
echo "Führe Migrationen aus..."
docker compose exec -T web python manage.py migrate

# Sammle Static Files
echo ""
echo "Sammle Static Files..."
docker compose exec -T web python manage.py collectstatic --noinput

echo ""
echo "✅ Sprint 1 Setup abgeschlossen!"
echo ""
echo "Nächste Schritte:"
echo "1. Erstelle Superuser: docker compose exec web python manage.py createsuperuser"
echo "2. Öffne Homepage: http://localhost:8000/"
echo "3. Öffne Admin: http://localhost:8000/admin"
