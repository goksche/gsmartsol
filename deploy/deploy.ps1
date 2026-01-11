# PowerShell Deployment-Skript für SSH-basiertes Deployment

$ErrorActionPreference = "Stop"

# Lade .env-Datei falls vorhanden
if (Test-Path ".env") {
    Get-Content ".env" | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            $name = $matches[1].Trim()
            $value = $matches[2].Trim()
            Set-Variable -Name $name -Value $value -Scope Script
        }
    }
}

$SSH_HOST = if ($env:SSH_HOST) { $env:SSH_HOST } else { "46.62.173.242" }
$SSH_USER = if ($env:SSH_USER) { $env:SSH_USER } else { "root" }
$SSH_PORT = if ($env:SSH_PORT) { $env:SSH_PORT } else { "22" }
$SSH_KEY_PATH = if ($env:SSH_KEY_PATH) { $env:SSH_KEY_PATH } else { "" }

Write-Host "=== GSMartsol Deployment ===" -ForegroundColor Green

# Prüfe ob SSH-Key vorhanden
if ([string]::IsNullOrEmpty($SSH_KEY_PATH) -or -not (Test-Path $SSH_KEY_PATH)) {
    Write-Host "Fehler: SSH-Key nicht gefunden unter $SSH_KEY_PATH" -ForegroundColor Red
    exit 1
}

Write-Host "Verbinde mit Server $SSH_USER@$SSH_HOST:$SSH_PORT..." -ForegroundColor Yellow

# Teste SSH-Verbindung (benötigt ssh.exe)
$sshTest = & ssh -i $SSH_KEY_PATH -p $SSH_PORT -o StrictHostKeyChecking=no $SSH_USER@$SSH_HOST "echo 'SSH-Verbindung erfolgreich'" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Fehler: SSH-Verbindung fehlgeschlagen" -ForegroundColor Red
    exit 1
}

Write-Host "SSH-Verbindung erfolgreich" -ForegroundColor Green

# Prüfe Docker Installation
Write-Host "Prüfe Docker-Installation..." -ForegroundColor Yellow
$dockerCheck = & ssh -i $SSH_KEY_PATH -p $SSH_PORT -o StrictHostKeyChecking=no $SSH_USER@$SSH_HOST "docker --version" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Docker nicht gefunden. Bitte manuell installieren." -ForegroundColor Yellow
}

# Erstelle Projekt-Verzeichnis
Write-Host "Erstelle Projekt-Verzeichnis..." -ForegroundColor Yellow
& ssh -i $SSH_KEY_PATH -p $SSH_PORT -o StrictHostKeyChecking=no $SSH_USER@$SSH_HOST "mkdir -p /opt/gsmartsol"

# Kopiere Projekt-Dateien (benötigt scp.exe)
Write-Host "Kopiere Projekt-Dateien..." -ForegroundColor Yellow
# Hinweis: Für Windows könnte rsync über WSL oder Git Bash verwendet werden
Write-Host "Hinweis: Verwende 'deploy.sh' über WSL oder Git Bash für vollständige Funktionalität" -ForegroundColor Yellow

Write-Host "=== Deployment-Skript bereit ====" -ForegroundColor Green
