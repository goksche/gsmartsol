#!/usr/bin/env python3
"""
Python-Skript zum Committen und Pushen nach GitHub via SSH
"""
import subprocess
import sys
import os

def run_git_command(cmd, cwd=None):
    """Führt einen Git-Befehl aus."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            cwd=cwd or os.getcwd(),
            capture_output=True,
            text=True,
            check=False
        )
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        return result.returncode == 0
    except Exception as e:
        print(f"Fehler beim Ausführen von Git-Befehl: {e}", file=sys.stderr)
        return False

def main():
    """Hauptfunktion."""
    repo_path = os.path.dirname(os.path.abspath(__file__))
    print(f"Arbeitsverzeichnis: {repo_path}")
    print()
    
    # Prüfe ob wir in einem Git-Repo sind
    if not os.path.exists(os.path.join(repo_path, '.git')):
        print("Fehler: Kein Git-Repository gefunden!")
        sys.exit(1)
    
    # Prüfe Remote-Config
    print("Prüfe Git-Remote-Konfiguration...")
    run_git_command("git remote -v", cwd=repo_path)
    print()
    
    # Setze Remote falls nicht vorhanden
    print("Setze Git-Remote (falls nicht vorhanden)...")
    run_git_command('git remote set-url origin git@github.com:goksche/gsmartsol.git', cwd=repo_path)
    run_git_command('git remote add origin git@github.com:goksche/gsmartsol.git', cwd=repo_path)
    print()
    
    # Zeige Status
    print("Git-Status:")
    run_git_command("git status", cwd=repo_path)
    print()
    
    # Füge alle Änderungen hinzu
    print("Füge alle Änderungen hinzu...")
    if not run_git_command("git add .", cwd=repo_path):
        print("Fehler beim Hinzufügen von Dateien!")
        sys.exit(1)
    print()
    
    # Commit-Message
    commit_message = """v0.4.0: Sprint 4 - Container-Management & Nginx Routing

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
Tag: v0.4"""
    
    # Committe
    print("Committen mit v0.4.0...")
    commit_cmd = f'git commit -m {repr(commit_message)}'
    if not run_git_command(commit_cmd, cwd=repo_path):
        print("Fehler beim Committen!")
        sys.exit(1)
    print()
    
    # Erstelle Tag
    print("Erstelle Git-Tag v0.4...")
    tag_message = "Version 0.4.0 - Sprint 4: Container-Management & Nginx Routing"
    if not run_git_command(f'git tag -a v0.4 -m {repr(tag_message)}', cwd=repo_path):
        print("Fehler beim Erstellen des Tags!")
        sys.exit(1)
    print()
    
    # Zeige Info
    print("✅ Commit erfolgreich erstellt!")
    print("✅ Git-Tag v0.4 erstellt!")
    print()
    print("Nächste Schritte (manuell):")
    print("  git push origin main")
    print("  git push origin --tags")
    print()
    print("Oder jetzt automatisch pushen? (j/n): ", end="")
    
    response = input().strip().lower()
    if response == 'j' or response == 'y' or response == 'yes':
        print()
        print("Pushe Commits...")
        if not run_git_command("git push origin main", cwd=repo_path):
            print("Fehler beim Pushen der Commits!")
            sys.exit(1)
        print()
        print("Pushe Tags...")
        if not run_git_command("git push origin --tags", cwd=repo_path):
            print("Fehler beim Pushen der Tags!")
            sys.exit(1)
        print()
        print("✅ Alles erfolgreich zu GitHub gepusht!")

if __name__ == '__main__':
    main()
