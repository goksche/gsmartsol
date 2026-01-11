# PowerShell Test-Skript für alle Tests

Write-Host "=== GSMartsol Tests ===" -ForegroundColor Green

Write-Host ""
Write-Host "1. Unit Tests..." -ForegroundColor Yellow
python manage.py test apps.tests.unit

Write-Host ""
Write-Host "2. Integration Tests..." -ForegroundColor Yellow
python manage.py test apps.tests.integration

Write-Host ""
Write-Host "3. E2E Tests..." -ForegroundColor Yellow
python manage.py test apps.tests.e2e

Write-Host ""
Write-Host "=== Alle Tests abgeschlossen ===" -ForegroundColor Green
