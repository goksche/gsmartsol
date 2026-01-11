# PowerShell Git Commit Script für Version 0.4.0

# Füge alle Änderungen hinzu
git add .

# Commit mit v0.4.0 Message
$commitMessage = @"
v0.4.0: Sprint 4 - Container-Management & Nginx Routing

Sprint 4: Container-Management & Nginx Routing ✅ ABGESCHLOSSEN

Implementierte Features:
- Docker Compose Generator (pro App eigene compose.yml)
- Container Lifecycle Management (Start, Stop, Remove)
- Nginx-Konfiguration Generator für Path-Based Routing (/App-X)
- Container-Status-Tracking (running, stopped, error, starting, stopping)
- Container-Isolation (separate Docker Networks pro App)
- Resource Limits (CPU, RAM, Disk) - Admin-konfigurierbar
- Automatisches Nginx-Reload bei Container-Änderungen

Neue Services:
- ComposeGenerator Service
- NginxConfigGenerator Service
- ContainerManagementService (zentraler Container-Management-Service)

Tests:
- Unit Tests: Compose-Generator, Nginx-Config-Generator, Container Management
- Integration Tests: Container-Start/Stop, Nginx-Routing, Netzwerk-Isolation
- E2E Tests: Container Management Service
- Regression: App-Upload, Login-System funktionieren weiterhin

Geänderte Dateien:
- apps/models.py - Resource Limits hinzugefügt
- apps/services/docker_service.py - Container Lifecycle Management
- apps/services/container_management_service.py - NEU
- apps/services/compose_generator.py - NEU
- apps/services/nginx_config_generator.py - NEU
- apps/admin.py - Container-Management-Actions
- nginx/nginx.conf - App-Routing-Konfiguration
- requirements.txt - PyYAML hinzugefügt
- apps/services/sprint_status.py - Sprint 4 als completed markiert

Version: 0.4.0
Tag: v0.4
"@

git commit -m $commitMessage

# Erstelle Git Tag
git tag -a v0.4 -m "Version 0.4.0 - Sprint 4: Container-Management & Nginx Routing"

Write-Host "✅ Commit erfolgreich mit v0.4.0 erstellt" -ForegroundColor Green
Write-Host "✅ Git Tag v0.4 erstellt" -ForegroundColor Green
Write-Host ""
Write-Host "Nächste Schritte:" -ForegroundColor Yellow
Write-Host "  git push"
Write-Host "  git push --tags"
