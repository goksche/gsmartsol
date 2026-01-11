# Changelog

Alle nennenswerten Änderungen an diesem Projekt werden in dieser Datei dokumentiert.

Das Format basiert auf [Keep a Changelog](https://keepachangelog.com/de/1.0.0/),
und dieses Projekt hält sich an [Semantic Versioning](https://semver.org/lang/de/).

## [0.1.0] - 2024-12-XX

### Hinzugefügt - Sprint 2: Benutzerverwaltung & OTP-System

#### Authentifizierung & Benutzerverwaltung
- ✅ OTP-Service für Einmal-Passwort-Generierung und -Versand
- ✅ E-Mail-OTP-System mit 6-stelligem Code (10 Min Gültigkeit)
- ✅ OTP-Versand per SMTP über Django E-Mail-System
- ✅ Login-Views mit OTP-Verifikation (`/login/`, `/login/verify/`)
- ✅ Session-Management mit Django Sessions
- ✅ Rollen-System mit Django Permissions (is_staff, is_superuser)
- ✅ E-Mail-Whitelist-System (WhitelistedEmail Model)
- ✅ Logout-Funktionalität

#### Services
- ✅ OTP Service (`apps/services/otp_service.py`)
  - OTP-Generierung (6-stellig, numerisch)
  - OTP-Versand per E-Mail
  - OTP-Validierung mit Rate-Limiting (max 3 Versuche)
  - Cache-basierte OTP-Speicherung

#### Models
- ✅ WhitelistedEmail Model für E-Mail-Whitelist-Verwaltung
- ✅ Erweiterte User-Model-Funktionalität

#### Views & Templates
- ✅ Login-Request-View (`login_request_otp`)
- ✅ Login-Verify-View (`login_verify_otp`)
- ✅ Logout-View
- ✅ Login-Templates (`templates/auth/login.html`, `templates/auth/login_verify.html`)

#### Tests
- ✅ Unit Tests für OTP-Service
- ✅ Unit Tests für User-Rollen
- ✅ Unit Tests für Whitelist-Validierung
- ✅ Integration Tests für Login-Flow
- ✅ E2E Tests für OTP-Login-Prozess

#### Dokumentation
- ✅ SPRINT2_FEEDBACK.md mit Implementierungsdetails
- ✅ Erweiterte README.md

### Hinzugefügt - Sprint 1: Basis-Infrastruktur & Django Setup

#### Server-Setup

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

