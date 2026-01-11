# Changelog

Alle nennenswerten Änderungen an diesem Projekt werden in dieser Datei dokumentiert.

Das Format basiert auf [Keep a Changelog](https://keepachangelog.com/de/1.0.0/),
und dieses Projekt hält sich an [Semantic Versioning](https://semver.org/lang/de/).

## [Unreleased]

### Hinzugefügt - Sprint 3: App-Registrierung & Docker Image Upload

#### App-Upload & Docker Image Management
- ✅ Docker Image Upload-Funktionalität im Admin-Interface
- ✅ File-Upload-Handler für Docker Images (max. 450MB, tar/tar.gz)
- ✅ Automatisches Image-Loading in Docker (`docker load`)
- ✅ Container-Naming Convention (gsmartsol-app-{id})
- ✅ Automatische Port-Zuweisung (8000-65535)
- ✅ Port-Kollisionsprüfung

#### Trivy Vulnerability Scanning
- ✅ Trivy-Integration für Docker Image-Scanning
- ✅ Automatisches Scanning beim Upload
- ✅ Scan-Ergebnisse mit Schweregrad-Kategorisierung (CRITICAL, HIGH, MEDIUM, LOW)
- ✅ Scan-Status-Tracking im App-Model
- ✅ JSON-Speicherung von Scan-Ergebnissen

#### Services
- ✅ Port Service (`apps/services/port_service.py`)
  - Automatische Port-Zuweisung
  - Port-Verfügbarkeitsprüfung
  - Kollisionsprüfung
- ✅ Docker Image Service (`apps/services/docker_image_service.py`)
  - Datei-Validierung
  - Upload auf Server via SFTP
  - Docker Image Loading
  - Label-Extraktion
- ✅ Trivy Service (`apps/services/trivy_service.py`)
  - Vulnerability-Scanning von tar-Dateien
  - Scanning von Docker Image-Namen
  - JSON-Parsing der Ergebnisse
- ✅ SSH Service erweitert
  - SFTP-Unterstützung für Datei-Uploads

#### Models
- ✅ App-Model erweitert:
  - `docker_image_file`: FileField für Image-Upload
  - `trivy_scan_status`: Scan-Status-Tracking
  - `trivy_scan_result`: JSONField für Scan-Ergebnisse
  - `trivy_scan_date`: Zeitstempel des Scans

#### Admin Interface
- ✅ App-Admin erweitert mit Docker Image Upload
- ✅ Automatische Verarbeitung: Upload → Scan → Load
- ✅ Trivy-Scan-Ergebnisse im Admin-Interface anzeigbar
- ✅ App-Form mit Validierung

#### Settings
- ✅ File-Upload-Größenlimits (450MB)
- ✅ Trivy-Konfiguration (Pfad, Cache-Verzeichnis)

#### Tests
- ✅ Unit Tests für Port-Service
- ✅ Integration Tests für App-Upload

#### Dokumentation & Skripte
- ✅ Trivy-Installations-Script (`install_trivy.sh`)

## [0.1.0] - 2026-01-XX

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

