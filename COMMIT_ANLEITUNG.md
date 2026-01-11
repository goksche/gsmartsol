# Git Commit Anleitung für v0.4.0

## Voraussetzungen

1. Git muss installiert sein
2. SSH-Key für GitHub muss konfiguriert sein
3. Git Remote muss auf `git@github.com:goksche/gsmartsol.git` gesetzt sein

## Schritte zum Committen

### 1. Remote prüfen/setzen

```bash
cd c:\Cursor\gsmartsol
git remote -v

# Falls Remote nicht gesetzt ist:
git remote add origin git@github.com:goksche/gsmartsol.git

# Falls Remote bereits existiert, aber falsche URL:
git remote set-url origin git@github.com:goksche/gsmartsol.git
```

### 2. Status prüfen

```bash
git status
```

### 3. Alle Änderungen hinzufügen

```bash
git add .
```

### 4. Committen

```bash
git commit -m "v0.4.0: Sprint 4 - Container-Management & Nginx Routing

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

Version: 0.4.0
Tag: v0.4"
```

### 5. Tag erstellen

```bash
git tag -a v0.4 -m "Version 0.4.0 - Sprint 4: Container-Management & Nginx Routing"
```

### 6. Zu GitHub pushen

```bash
# Commits pushen
git push origin main

# Tags pushen
git push origin --tags
```

## Alternative: PowerShell-Skript verwenden

Falls Git installiert ist, kannst du das vorbereitete Skript verwenden:

```powershell
cd c:\Cursor\gsmartsol
.\git_commit_v0.4.ps1
```

## Alternative: Bash-Skript verwenden

```bash
cd c:\Cursor\gsmartsol
bash git_commit_v0.4.sh
```

## Fehlerbehebung

### Git nicht gefunden
- Git von https://git-scm.com/downloads installieren
- Git zum PATH hinzufügen
- Terminal/Editor neu starten

### SSH-Key nicht konfiguriert
```bash
# SSH-Key generieren (falls noch nicht vorhanden)
ssh-keygen -t ed25519 -C "deine-email@example.com"

# SSH-Key zu GitHub hinzufügen
cat ~/.ssh/id_ed25519.pub
# Inhalt in GitHub unter Settings > SSH and GPG keys einfügen

# Verbindung testen
ssh -T git@github.com
```

### Remote-Zugriff verweigert
- Stelle sicher, dass der SSH-Key zu GitHub hinzugefügt wurde
- Teste die SSH-Verbindung: `ssh -T git@github.com`
- Prüfe Remote-URL: `git remote -v`
