---
name: GSMartsol Plattform - 8 Sprint Plan
overview: Umsetzung einer Docker-basierten Web-App-Testplattform mit Django, PostgreSQL, Nginx und Feedback-System in 8 Sprints mit inkrementeller Entwicklung und umfassenden Tests.
version: 0.3.0
current_release: v0.3.0 (2025-01)
release_date: 2024-12-XX
todos:
  - id: sprint1-infrastructure
    content: "Sprint 1: Django Setup, Docker-Compose, PostgreSQL, Basis-Models, Admin-Interface"
    status: completed
  - id: sprint2-auth
    content: "Sprint 2: OTP-System, E-Mail-Whitelist, Login, Rollen-System"
    status: completed
    dependencies:
      - sprint1-infrastructure
  - id: sprint3-app-upload
    content: "Sprint 3: App-Upload, Trivy-Scanning, Port-Management, Docker Image Loading"
    status: pending
    dependencies:
      - sprint2-auth
  - id: sprint4-container-mgmt
    content: "Sprint 4: Container-Management, Nginx-Routing, Isolation, Resource Limits"
    status: pending
    dependencies:
      - sprint3-app-upload
  - id: sprint5-dashboard
    content: "Sprint 5: Dashboard mit App-Kacheln, Status-Anzeige, moderne UI"
    status: pending
    dependencies:
      - sprint4-container-mgmt
  - id: sprint6-feedback-api
    content: "Sprint 6: Feedback-Model, REST-API, JWT-Authentifizierung"
    status: pending
    dependencies:
      - sprint5-dashboard
  - id: sprint7-feedback-widget
    content: "Sprint 7: JavaScript-Widget, schwebender Button, API-Integration"
    status: pending
    dependencies:
      - sprint6-feedback-api
  - id: sprint8-feedback-admin
    content: "Sprint 8: Feedback-Verwaltung, Auswertungen, Trivy-Cronjob, Finalisierung"
    status: pending
    dependencies:
      - sprint7-feedback-widget
---

# GSMartsol Plattform - 8 Sprint Umsetzungsplan

## Sprint-Übersicht

Die Plattform wird in 8 Sprints umgesetzt, wobei jeder Sprint Tests (Unit + Integration + E2E) und Regressionstests für bisherige Funktionen enthält.

**Wichtig:** Nach jedem Sprint wird der Projektstatus auf der Homepage (`/`) aktualisiert, um den aktuellen Fortschritt zu visualisieren. Später (ab Sprint 5) wird der Projektstatus auch im Dashboard angezeigt.

### Todo-Übersicht

- ✅ **Sprint 1:** Django Setup, Docker-Compose, PostgreSQL, Basis-Models, Admin-Interface (completed)
- ✅ **Sprint 2:** OTP-System, E-Mail-Whitelist, Login, Rollen-System (completed - v0.1.0)
- ⏳ **Sprint 3:** App-Upload, Trivy-Scanning, Port-Management, Docker Image Loading (pending)
- ⏳ **Sprint 4:** Container-Management, Nginx-Routing, Isolation, Resource Limits (pending)
- ⏳ **Sprint 5:** Dashboard mit App-Kacheln, Status-Anzeige, moderne UI (pending)
- ⏳ **Sprint 6:** Feedback-Model, REST-API, JWT-Authentifizierung (pending)
- ⏳ **Sprint 7:** JavaScript-Widget, schwebender Button, API-Integration (pending)
- ⏳ **Sprint 8:** Feedback-Verwaltung, Auswertungen, Trivy-Cronjob, Finalisierung (pending)

## Sprint 1: Basis-Infrastruktur & Django Setup ✅ (Version 0.1.0)

**Ziel:** Grundlegende Infrastruktur und Django-Projekt aufsetzen

**Status:** ✅ Abgeschlossen (v0.1.0 Release)

**Aufgaben:**

- **Server-Setup (Ubuntu 24.04):**
- SSH-Verbindung über Zertifikat konfigurieren und testen
- Docker und Docker Compose auf Server installieren (via SSH)
- Nginx auf Server installieren und Basis-Konfiguration
- PostgreSQL auf Server installieren oder als Container
- Firewall-Regeln konfigurieren (Ports 80, 443, SSH)
- Benutzer und Berechtigungen für Docker-Zugriff einrichten
- **Lokale Entwicklung:**
- Django-Projekt initialisieren mit PostgreSQL-Verbindung
- Docker-Compose für Plattform-Container (Django + PostgreSQL + Nginx)
- Django Settings konfigurieren (Datenbank, Static Files, Media Files)
- Basis-Models: User (Django Auth erweitert), App (Container-Metadaten)
- Django Admin Interface aktivieren
- Basis-Templates und Static Files Setup
- Docker Socket Mount für Container-Management vorbereiten
- **Homepage mit Sprint-Status:**
- Homepage-View erstellen (`/`)
- Sprint-Status-Service für Status-Tracking
- Template für Projektstatus-Anzeige
- **Deployment-Vorbereitung:**
- Deployment-Skripte für SSH-basiertes Deployment
- Umgebungsvariablen-Management (.env-Dateien)

**Tests:**

- Unit Tests: Django Models, Settings
- Integration Tests: Datenbankverbindung, Docker Socket Zugriff, SSH-Verbindung zum Server (Zertifikat-basiert)
- E2E Tests: Admin-Interface Login, Basis-Navigation, Server-Zugriff via SSH

**Deliverables:**

- Laufende Django-Anwendung in Docker
- PostgreSQL Datenbank verbunden
- Admin-Interface erreichbar
- Homepage mit Sprint-Status erreichbar (`/`)

---

## Sprint 2: Benutzerverwaltung & OTP-System ✅ (Version 0.1.0)

**Ziel:** Authentifizierung und Benutzerverwaltung implementieren

**Status:** ✅ Abgeschlossen (v0.1.0 Release)

**Aufgaben:**

- ✅ Eigene OTP-Service-Implementierung (statt django-otp package) - `apps/services/otp_service.py`
- ✅ OTP-Versand per SMTP über Django E-Mail-System konfiguriert
- ✅ E-Mail-Whitelist System (Model: WhitelistedEmail)
- ✅ Login-Views mit OTP-Eingabe (`/login/`, `/login/verify/`)
- ✅ Session-Management mit Django Sessions (statt JWT in Cookie für Web-App)
- ✅ Rollen-System (Admin, Benutzer) mit Django Permissions (is_staff, is_superuser)
- ✅ Benutzerverwaltung im Admin-Interface
- ✅ Logout-Funktionalität

**Implementierungsdetails:**

- **OTP-Service:**
  - OTP-Generierung (6-stellig, numerisch)
  - OTP-Gültigkeit: 10 Minuten
  - Rate-Limiting: Max 3 Versuche pro OTP
  - Cache-basierte OTP-Speicherung (Django Cache)
  
- **Login-Flow:**
  1. E-Mail-Eingabe (`/login/`) - Prüft Whitelist
  2. OTP-Versand per E-Mail
  3. OTP-Eingabe (`/login/verify/`) - Validiert OTP
  4. Session-Erstellung und Redirect

**Tests:**

- ✅ Unit Tests: OTP-Service, OTP-Generierung, OTP-Validierung, Whitelist-Validierung, User-Rollen
- ✅ Integration Tests: Login-Flow, OTP-Validierung, Session-Management
- ✅ E2E Tests: Kompletter OTP-Login-Prozess, Rollen-basierte Zugriffe
- ✅ Regression: Admin-Interface weiterhin erreichbar

**Deliverables:**

- ✅ Funktionsfähiges OTP-Login-System
- ✅ Benutzerverwaltung mit Rollen
- ✅ E-Mail-Whitelist-Verwaltung
- ✅ Login-Templates (`templates/auth/login.html`, `templates/auth/login_verify.html`)

**Release-Information:**

- **Version:** 0.1.0 (v0.1) - Initial release with OTP authentication, user management, and deployment infrastructure
- **Version:** 0.3.0 (v0.3) - E-Mail-Versand funktionsfähig, OTP-Verifizierungsfehler behoben, SSL-Zertifikatsprobleme gelöst

---

## Sprint 3: App-Registrierung & Docker Image Upload

**Ziel:** Apps können hochgeladen und registriert werden

**Aufgaben:**

- **Server-Setup:**
- Trivy auf Server installieren (via SSH)
- Trivy-Integration für Vulnerability-Scanning beim Upload (via SSH-Befehl)
- **Lokale Entwicklung:**
- App-Model erweitern (Image-Upload, Metadaten)
- File-Upload-Handler für Docker Images (max 450MB, /tmp)
- Image-Loading in Docker (`docker load` - auf Server via SSH oder lokal)
- Port-Management System (automatische Zuweisung, Kollisionsprüfung)
- Container-Naming Convention (gsmartsol-app-{app-id})
- Docker Labels System für Container-Identifikation
- App-Registrierung im Admin-Interface

**Tests:**

- Unit Tests: Port-Zuweisung, Image-Validierung, Trivy-Integration
- Integration Tests: Docker Image Upload & Load, Container-Erstellung
- E2E Tests: App-Upload über Admin-Interface, Vulnerability-Scanning
- Regression: Login-System weiterhin funktionsfähig

**Deliverables:**

- App-Upload-Funktionalität
- Automatisches Vulnerability-Scanning
- Port-Management System

---

## Sprint 4: Container-Management & Nginx Routing

**Ziel:** Container können gestartet/gestoppt werden und sind über Nginx erreichbar

**Aufgaben:**

- Docker Compose Generator (pro App eigene compose.yml)
- Container Lifecycle Management (Start, Stop, Remove) - via Docker API
- **Nginx-Konfiguration auf Server (via SSH):**
- Nginx-Konfiguration Generator für Path-Based Routing (/App-X)
- Dynamisches Nginx-Reload bei Container-Änderungen (SSH-Befehl: `nginx -s reload`)
- Nginx-Config-Dateien auf Server verwalten (via SSH/SCP)
- SSL/TLS-Konfiguration vorbereiten (für später)
- Container-Status-Tracking (running, stopped, error)
- Named Volumes Management pro App
- Resource Limits Konfiguration (CPU, RAM, Disk) - Admin-konfigurierbar
- Container-Isolation (separate Docker Networks pro App)
- SSH-basierte Server-Interaktion für Container-Management

**Tests:**

- Unit Tests: Compose-Generator, Nginx-Config-Generator, Status-Tracking
- Integration Tests: Container-Start/Stop, Nginx-Routing, Netzwerk-Isolation
- E2E Tests: App-Container über Nginx erreichbar, Start/Stop-Funktionalität
- Regression: App-Upload, Login-System funktionieren weiterhin

**Deliverables:**

- Container-Management (Start/Stop/Remove)
- Nginx-Routing zu Apps funktionsfähig
- Container-Isolation implementiert
- **Hinweis:** Sprint-Status auf Homepage aktualisieren (Sprint 4 als completed markieren)

---

## Sprint 5: Dashboard - App-Übersicht & Status

**Ziel:** Benutzer-Dashboard mit App-Kacheln und Status-Anzeige

**Aufgaben:**

- Dashboard-View mit App-Liste (nur für Benutzer zugängliche Apps)
- App-Kacheln UI (modern, dunkles Design)
- Container-Status-Anzeige (running/stopped/error)
- Basis-Metriken (Uptime, Zugänglichkeit)
- Responsive Design (Tailwind CSS oder ähnlich)
- Dashboard-Template mit Navigation
- Berechtigungsprüfung (nur Admin-definierte Apps sichtbar)

**Tests:**

- Unit Tests: Berechtigungslogik, Status-Aggregation
- Integration Tests: Dashboard-Datenabfrage, App-Filterung nach Berechtigung
- E2E Tests: Dashboard-Anzeige, Status-Updates, Navigation
- Regression: Container-Management, Login funktionieren weiterhin

**Deliverables:**

- Funktionsfähiges Dashboard mit App-Kacheln
- Status-Anzeige für Container
- Moderne UI (dunkles Design)
- **Hinweis:** Projektstatus wird nun auch im Dashboard angezeigt (zusätzlich zur Homepage)

---

## Sprint 6: Feedback-System - Backend & API

**Ziel:** Feedback-Backend und REST-API für Widget

**Aufgaben:**

- Feedback-Model (App-ID, User-ID, Timestamp, Kommentar, Kategorie, Sterne)
- Django REST Framework Setup
- Feedback-API-Endpunkte (POST /api/feedback, GET /api/feedback)
- JWT-Authentifizierung für API (Cookie-basiert)
- Feedback-Validierung und -Speicherung
- Kategorien: Bug-Report, Verbesserung, Design, Bewertung
- API-Dokumentation (DRF Schema)

**Tests:**

- Unit Tests: Feedback-Model, API-Serializer, Validierung
- Integration Tests: API-Endpunkte, JWT-Authentifizierung, Datenbank-Speicherung
- E2E Tests: Feedback über API erstellen, Authentifizierung
- Regression: Dashboard, Container-Management funktionieren weiterhin

**Deliverables:**

- Feedback-REST-API funktionsfähig
- JWT-Authentifizierung für API
- Feedback-Datenmodell implementiert

---

## Sprint 7: Feedback-Widget (JavaScript) & Integration

**Ziel:** Feedback-Widget als JavaScript für Apps

**Aufgaben:**

- JavaScript-Widget erstellen (schwebender Button)
- Widget-Loader-Script (lädt von Plattform-Server)
- Widget-UI (Modal/Dialog für Feedback-Eingabe)
- Integration mit Feedback-API (JWT aus Cookie)
- App-ID-Übergabe via data-Attribut
- Widget-Styling (dunkles Design, konsistent mit Plattform)
- CORS-Konfiguration falls nötig
- Widget-Dokumentation für Entwickler

**Tests:**

- Unit Tests: Widget-JavaScript-Logik, API-Aufrufe
- Integration Tests: Widget in Test-App integriert, Feedback-Versand
- E2E Tests: Widget in App sichtbar, Feedback-Eingabe und -Versand
- Regression: Feedback-API, Dashboard funktionieren weiterhin

**Deliverables:**

- Funktionsfähiges Feedback-Widget (JavaScript)
- Widget-Integration in Apps möglich
- Entwickler-Dokumentation

---

## Sprint 8: Feedback-Verwaltung & Abschluss

**Ziel:** Admin-Feedback-Verwaltung und Projektabschluss

**Aufgaben:**

- Feedback-Verwaltungs-Interface im Admin
- Feedback-Liste mit Filterung (App, Kategorie, Zeitraum)
- Feedback-Details-Ansicht
- Basis-Auswertungen (Durchschnittssterne, Kategorien-Verteilung)
- **Server-Setup:**
- Tägliches Trivy-Scanning (Cronjob auf Server via SSH einrichten)
- Scan-Ergebnisse in Django-Datenbank speichern
- Container-Metriken-Erweiterung (CPU, RAM - optional für später)
- Finale Tests und Bug-Fixes
- Dokumentation vervollständigen

**Tests:**

- Unit Tests: Feedback-Filterung, Auswertungslogik
- Integration Tests: Feedback-Verwaltung, Trivy-Cronjob
- E2E Tests: Kompletter Workflow (Upload → Deploy → Feedback → Verwaltung)
- Regression: Alle bisherigen Features funktionieren
- Performance-Tests: 10-20 Apps gleichzeitig

**Deliverables:**

- Feedback-Verwaltung für Admin
- Tägliches Vulnerability-Scanning
- Vollständig getestete MVP-Plattform
- Dokumentation

---

## Technische Architektur

### Server-Umgebung

- **Betriebssystem:** Ubuntu 24.04
- **Zugriff:** SSH-Verbindung über Zertifikat (kein Passwort)
- **Server-Adresse:** 46.62.173.242
- **Domain:** gsmartsol.ch
- **Installierte Services:** Docker, Docker Compose, Nginx, PostgreSQL (optional als Container)
- **SSH-Verwaltung:** Alle Server-Operationen (Nginx-Config, Container-Management) erfolgen via SSH

### Datenbank-Models (PostgreSQL)

- `User` (Django Auth erweitert)
- `WhitelistedEmail`
- `App` (Container-Metadaten, Ports, Status)
- `Feedback` (App-ID, User-ID, Kommentar, Kategorie, Sterne)

### Docker-Architektur

- **Plattform-Container:** Django + PostgreSQL + Nginx (auf Server)
- **App-Container:** Dynamisch erstellt, isolierte Networks
- **Volume-Management:** Named Volumes pro App
- **Docker Socket:** Mount für Container-Management von Django aus

### API-Endpunkte

- `/api/feedback` (POST, GET)
- `/api/apps` (GET - für Dashboard)
- Admin-Interface: Django Admin

### Sicherheit

- Trivy-Scanning beim Upload + täglich (auf Server via SSH)
- Container-Isolation (separate Networks)
- OTP-basierte Authentifizierung (aktuell: Django Sessions)
- JWT-Authentifizierung (geplant für Sprint 6 - API)
- Resource Limits pro Container
- E-Mail-Whitelist-System für Zugriffskontrolle
- Rate-Limiting für OTP-Versand und -Validierung

### Deployment & Server-Management

**WICHTIG:** Alle Code-Änderungen müssen IMMER direkt auf dem Server deployed werden (über `deploy/deploy.sh` oder SSH-Befehle), nicht nur lokal implementiert. Das Deployment erfolgt direkt nach der Implementierung.

- **SSH-basierte Operationen:**
- Nginx-Konfiguration Updates (Config-Dateien per SCP hochladen, Reload via SSH)
- Container-Management (Docker-Befehle können lokal oder via SSH ausgeführt werden)
- Trivy-Scanning (auf Server installiert, täglicher Cronjob)
- Log-Zugriff und Monitoring via SSH
- **Lokale Entwicklung:**
- Django-Entwicklung lokal
- Tests lokal ausführen
- Deployment-Skripte für SSH-basiertes Deployment

---

## Test-Strategie pro Sprint

1. **Unit Tests:** Django Models, Services, Utilities
2. **Integration Tests:** API-Endpunkte, Docker-Interaktionen, Datenbank
3. **E2E Tests:** Komplette User-Flows
4. **Regression Tests:** Alle bisherigen Features prüfen

## Definition of Done pro Sprint

- Alle geplanten Features implementiert
- Unit + Integration + E2E Tests geschrieben und bestanden
- Regressionstests bestanden
- Code-Review (falls Team vorhanden)
- Dokumentation aktualisiert

---

## Release-Informationen

### Version 0.3.0 (v0.3) - 2025-01-11

**Status:** ✅ Released

**Enthaltene Sprints:**
- Sprint 1: Basis-Infrastruktur & Django Setup ✅
- Sprint 2: Benutzerverwaltung & OTP-System ✅

**Hauptfeatures:**
- Django-Projekt mit PostgreSQL-Verbindung
- Docker-Compose Setup für lokale Entwicklung
- Deployment-Skripte für SSH-basiertes Deployment
- OTP-basiertes Authentifizierungssystem
- E-Mail-Whitelist-Verwaltung
- Rollen-System mit Django Permissions
- Umfassendes Test-Suite (Unit, Integration, E2E)
- Homepage mit Sprint-Status-Tracking
- **E-Mail-Versand über SMTP funktionsfähig (smtp.gsmartsol.ch)**
- **SSL-Zertifikatsprobleme gelöst (unverifizierter Context)**
- **OTP-Verifizierungsfehler behoben (cache.ttl() Problem)**

**Bugfixes:**
- Behoben: `AttributeError: 'LocMemCache' object has no attribute 'ttl'` in OTP-Verifizierung
- Behoben: SSL-Zertifikatsfehler beim E-Mail-Versand
- Behoben: E-Mail-Authentifizierung funktioniert jetzt korrekt

**Versionsinformationen:**
- Versionsnummer: `__version__ = '0.3.0'` in `gsmartsol/__init__.py`
- Git Tag: `v0.3`
- Changelog: Aktualisiert in `CHANGELOG.md`

**Technische Stack:**
- Django 5.0+
- PostgreSQL 16
- Python 3.11
- Docker Compose 3.8
- Nginx

**Nächste Version (geplant):**
- Version 0.4.0: Sprint 3 - App-Upload & Docker Image Management

---

### Version 0.1.0 (v0.1) - 2024-12-XX

**Status:** ✅ Released

**Enthaltene Sprints:**
- Sprint 1: Basis-Infrastruktur & Django Setup ✅
- Sprint 2: Benutzerverwaltung & OTP-System ✅

**Hauptfeatures:**
- Django-Projekt mit PostgreSQL-Verbindung
- Docker-Compose Setup für lokale Entwicklung
- Deployment-Skripte für SSH-basiertes Deployment
- OTP-basiertes Authentifizierungssystem
- E-Mail-Whitelist-Verwaltung
- Rollen-System mit Django Permissions
- Umfassendes Test-Suite (Unit, Integration, E2E)
- Homepage mit Sprint-Status-Tracking

**Versionsinformationen:**
- Versionsnummer: `__version__ = '0.1.0'` in `gsmartsol/__init__.py`
- Git Tag: `v0.1`
- Changelog: Aktualisiert in `CHANGELOG.md`