# PowerShell Setup-Skript für Sprint 1

$ErrorActionPreference = "Stop"

Write-Host "=== GSMartsol Sprint 1 Setup ===" -ForegroundColor Green

# Prüfe ob .env existiert
if (-not (Test-Path ".env")) {
    Write-Host "Erstelle .env-Datei aus env.example..." -ForegroundColor Yellow
    Copy-Item "env.example" ".env"
    Write-Host "⚠️  Bitte bearbeite .env-Datei mit deinen Werten!" -ForegroundColor Yellow
}

# Baue Docker Images
Write-Host ""
Write-Host "Baue Docker Images..." -ForegroundColor Yellow
docker compose build

# Starte Container
Write-Host ""
Write-Host "Starte Container..." -ForegroundColor Yellow
docker compose up -d

# Warte auf Datenbank
Write-Host ""
Write-Host "Warte auf Datenbank..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Erstelle Migrationen
Write-Host ""
Write-Host "Erstelle Datenbank-Migrationen..." -ForegroundColor Yellow
docker compose exec -T web python manage.py makemigrations

# Führe Migrationen aus
Write-Host ""
Write-Host "Führe Migrationen aus..." -ForegroundColor Yellow
docker compose exec -T web python manage.py migrate

# Sammle Static Files
Write-Host ""
Write-Host "Sammle Static Files..." -ForegroundColor Yellow
docker compose exec -T web python manage.py collectstatic --noinput

Write-Host ""
Write-Host "✅ Sprint 1 Setup abgeschlossen!" -ForegroundColor Green
Write-Host ""
Write-Host "Nächste Schritte:" -ForegroundColor Cyan
Write-Host "1. Erstelle Superuser: docker compose exec web python manage.py createsuperuser"
Write-Host "2. Öffne Homepage: http://localhost:8000/"
Write-Host "3. Öffne Admin: http://localhost:8000/admin"
