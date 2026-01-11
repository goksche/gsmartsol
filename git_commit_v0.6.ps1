# PowerShell Git Commit Script für Version 0.6.0

$ErrorActionPreference = "Stop"

Write-Host "=== Git Commit für v0.6.0 ===" -ForegroundColor Green

# Prüfe ob wir im Git-Repository sind
if (-not (Test-Path ".git")) {
    Write-Host "Fehler: Kein Git-Repository gefunden" -ForegroundColor Red
    exit 1
}

# Stage alle Änderungen
Write-Host "Stage alle Änderungen..." -ForegroundColor Yellow
git add -A

# Erstelle Commit-Message
$commitMessage = @"
Release v0.6.0: Sprint 6 - Feedback-System Backend & API

- Feedback-Model implementiert (Kategorien: Bug-Report, Verbesserung, Design, Bewertung)
- REST-API für Feedback-Verwaltung (POST /api/feedback, GET /api/feedback)
- JWT-Authentifizierung für API (Cookie- und Header-basiert)
- CookieJWTAuthentication für Cookie-Support
- Feedback-Serializer mit Validierung
- Admin-Interface für Feedback-Verwaltung
- Umfassendes Test-Suite (Unit, Integration, E2E, Regression)
- Version auf 0.6.0 aktualisiert
- Sprint-Status aktualisiert (Sprint 6 als completed markiert)
"@

# Führe Commit durch
Write-Host "Führe Git-Commit durch..." -ForegroundColor Yellow
git commit -m $commitMessage

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Git-Commit erfolgreich" -ForegroundColor Green
} else {
    Write-Host "Fehler: Git-Commit fehlgeschlagen" -ForegroundColor Red
    exit 1
}

# Erstelle Git Tag
Write-Host "Erstelle Git-Tag v0.6..." -ForegroundColor Yellow
git tag -a v0.6 -m "Version 0.6.0 - Sprint 6: Feedback-System Backend & API"

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Git Tag v0.6 erstellt" -ForegroundColor Green
} else {
    Write-Host "Fehler: Git-Tag konnte nicht erstellt werden" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "✅ Git-Commit und Tag erfolgreich erstellt!" -ForegroundColor Green
Write-Host ""
Write-Host "Nächste Schritte:" -ForegroundColor Cyan
Write-Host "  git push" -ForegroundColor White
Write-Host "  git push origin --tags" -ForegroundColor White
