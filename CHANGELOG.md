# Changelog

## Sprint 1: Basis-Infrastruktur & Django Setup

### Implementiert

#### Server-Setup
- ✅ Deployment-Skripte für SSH-basiertes Deployment (`deploy/deploy.sh`, `deploy/deploy.ps1`)
- ✅ Automatische Installation von Docker, Docker Compose, Nginx auf Server
- ✅ SSH-Verbindung über Zertifikat vorbereitet
- ✅ SSL/HTTPS Konfiguration mit Let's Encrypt
- ✅ HTTPS-Server auf Port 443 konfiguriert
- ✅ HTTP → HTTPS Weiterleitung für gsmartsol.ch
- ✅ SSL-Zertifikate automatisch verwaltbar (Certbot)
- ✅ Let's Encrypt SSL-Zertifikate installiert
- ✅ HTTPS-Server konfiguriert
- ✅ HTTP-Weiterleitung auf HTTPS für Domain

#### Lokale Entwicklung
- ✅ Django-Projekt initialisiert mit PostgreSQL-Verbindung
- ✅ Docker-Compose für Plattform-Container (Django + PostgreSQL + Nginx)
- ✅ Django Settings konfiguriert (Datenbank, Static Files, Media Files)
- ✅ Basis-Models: User (Django Auth erweitert), App (Container-Metadaten)
- ✅ Django Admin Interface aktiviert und konfiguriert
- ✅ Basis-Templates und Static Files Setup
- ✅ Docker Socket Mount für Container-Management vorbereitet
- ✅ Homepage mit Sprint-Status (`/`)
- ✅ Sprint-Status-Service für Status-Tracking

#### Services
- ✅ Docker Service (`apps/services/docker_service.py`) für Container-Management
- ✅ SSH Service (`apps/services/ssh_service.py`) für Server-Operationen

#### Tests
- ✅ Unit Tests: Django Models, Settings
- ✅ Integration Tests: Datenbankverbindung, Docker Socket Zugriff, SSH-Verbindung
- ✅ E2E Tests: Admin-Interface Login, Basis-Navigation

#### Dokumentation
- ✅ README.md mit Schnellstart-Anleitung
- ✅ env.example für Umgebungsvariablen
- ✅ Makefile für einfache Befehle

### Technische Details

- **Django Version:** 5.0+
- **PostgreSQL Version:** 16
- **Python Version:** 3.11
- **Docker Compose:** 3.8

### Nächste Schritte (Sprint 2)

- OTP-System implementieren
- E-Mail-Whitelist
- Login-View mit OTP
- Rollen-System
