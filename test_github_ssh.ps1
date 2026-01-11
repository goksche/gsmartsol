# Teste SSH-Verbindung zu GitHub
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

Write-Host "=== Teste SSH-Verbindung zu GitHub ===" -ForegroundColor Yellow
ssh -T git@github.com 2>&1

if ($LASTEXITCODE -eq 0 -or $LASTEXITCODE -eq 1) {
    Write-Host "`n✅ SSH-Verbindung erfolgreich!" -ForegroundColor Green
    Write-Host "Du kannst jetzt zu GitHub pushen mit:" -ForegroundColor Cyan
    Write-Host "  git push origin main" -ForegroundColor White
    Write-Host "  git push origin --tags" -ForegroundColor White
} else {
    Write-Host "`n❌ SSH-Verbindung fehlgeschlagen" -ForegroundColor Red
    Write-Host "Bitte stelle sicher, dass der SSH-Key zu GitHub hinzugefügt wurde:" -ForegroundColor Yellow
    Write-Host "  URL: https://github.com/settings/keys" -ForegroundColor Cyan
}
