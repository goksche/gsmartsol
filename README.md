# GSmartSolutions Plattform

Docker-basierte Web-App-Testplattform mit Django, PostgreSQL, Nginx und Feedback-System.

## Projektstruktur

```
gsmartsol/
├── apps/                    # Django App
│   ├── models.py           # User, App Models
│   ├── admin.py            # Admin-Konfiguration
│   └── services/           # Docker, SSH Services
├── gsmartsol/              # Django Projekt
│   ├── settings.py         # Django Settings
│   └── urls.py            # URL-Konfiguration
├── templates/              # Django Templates
├── static/                 # Static Files (CSS, JS)
├── nginx/                  # Nginx-Konfiguration
├── deploy/                 # Deployment-Skripte
├── docker-compose.yml     # Docker Compose Konfiguration
├── Dockerfile             # Django Container
└── requirements.txt       # Python Dependencies
```

## Schnellstart

### Voraussetzungen

- Docker und Docker Compose
- Python 3.11+ (für lokale Entwicklung)
- SSH-Zugriff zum Server (Zertifikat-basiert)

### Lokale Entwicklung

**Option 1: Automatisches Setup (empfohlen)**
```bash
# Linux/Mac
bash setup_sprint1.sh

# Windows (PowerShell)
.\setup_sprint1.ps1
```

**Option 2: Manuelles Setup**

1. **Umgebungsvariablen einrichten:**
   ```bash
   cp env.example .env
   # Bearbeite .env mit deinen Werten
   ```

2. **Docker Container starten:**
   ```bash
   docker compose up -d
   ```

3. **Datenbank-Migrationen erstellen und ausführen:**
   ```bash
   docker compose exec web python manage.py makemigrations
   docker compose exec web python manage.py migrate
   ```

4. **Static Files sammeln:**
   ```bash
   docker compose exec web python manage.py collectstatic --noinput
   ```

5. **Superuser erstellen:**
   ```bash
   docker compose exec web python manage.py createsuperuser
   ```

5. **Homepage mit Projektstatus öffnen:**
   - Lokal: http://localhost:8000/
   - Auf Server: https://gsmartsol.ch/ (HTTP wird auf HTTPS weitergeleitet)
   - Auf Server (IP): http://46.62.173.242/ (nur HTTP, kein SSL)

6. **Admin-Interface öffnen:**
   - Lokal: http://localhost:8000/admin
   - Admin-Interface: https://gsmartsol.ch/admin

### Server-Deployment

1. **SSH-Key konfigurieren:**
   - Stelle sicher, dass dein SSH-Key in `.env` als `SSH_KEY_PATH` angegeben ist

2. **Deployment ausführen:**
   ```bash
   # Linux/Mac
   bash deploy/deploy.sh
   
   # Windows (über WSL oder Git Bash)
   bash deploy/deploy.sh
   ```

Das Deployment-Skript:
- Prüft SSH-Verbindung
- Installiert Docker, Docker Compose, Nginx (falls nicht vorhanden)
- Kopiert Projekt-Dateien auf den Server
- Führt Migrationen aus
- Startet Container

3. **Nach dem Deployment öffnen:**
   - Homepage mit Projektstatus: https://gsmartsol.ch/ (HTTP wird auf HTTPS weitergeleitet)
   - Auf Server (IP): http://46.62.173.242/ (nur HTTP, kein SSL)
   - Admin-Interface: https://gsmartsol.ch/admin

## HTTPS/SSL Konfiguration

Die Anwendung verwendet Let's Encrypt SSL-Zertifikate für HTTPS.

- **Domain:** https://gsmartsol.ch
- **Zertifikat:** Let's Encrypt (automatische Verlängerung konfiguriert)
- **HTTP-Weiterleitung:** http://gsmartsol.ch wird automatisch auf https://gsmartsol.ch weitergeleitet
- **IP-Zugriff:** http://46.62.173.242 bleibt ohne SSL (für direkten IP-Zugriff)

Die SSL-Zertifikate werden automatisch von Certbot verwaltet und alle 90 Tage erneuert.

## Umgebungsvariablen

Siehe `env.example` für alle verfügbaren Variablen:

- `POSTGRES_*`: Datenbank-Konfiguration
- `SECRET_KEY`: Django Secret Key
- `DEBUG`: Debug-Modus (True/False)
- `ALLOWED_HOSTS`: Erlaubte Hosts (komma-separiert)
- `SSH_*`: SSH-Server-Konfiguration

## Tests

```bash
# Unit Tests
docker compose exec web python manage.py test apps.tests.unit

# Integration Tests
docker compose exec web python manage.py test apps.tests.integration

# Alle Tests
docker compose exec web python manage.py test
```

## Technologie-Stack

- **Backend:** Django 5.0+
- **Datenbank:** PostgreSQL 16
- **Webserver:** Nginx
- **Container:** Docker, Docker Compose
- **Python Packages:** psycopg2, docker, paramiko

## Sprint 1 Status

✅ Django-Projekt initialisiert
✅ Docker-Compose Konfiguration
✅ PostgreSQL-Verbindung
✅ Basis-Models (User, App)
✅ Django Admin Interface
✅ Templates und Static Files
✅ Docker Socket Mount vorbereitet
✅ Deployment-Skripte
✅ Umgebungsvariablen-Management
✅ Homepage mit Sprint-Status

## Nächste Schritte (Sprint 2)

- OTP-System implementieren
- E-Mail-Whitelist
- Login-View mit OTP
- Rollen-System
