# Feedback zum Sprint-Plan für Sprint 2

## ✅ Was gut funktioniert hat (Sprint 1)

1. **Klare Struktur**: Die Aufteilung in Server-Setup und lokale Entwicklung ist sinnvoll
2. **Test-Strategie**: Die drei Test-Ebenen (Unit, Integration, E2E) sind gut definiert
3. **Docker-Architektur**: Die Container-Struktur ist solide aufgebaut
4. **Services-Layer**: Docker- und SSH-Services sind bereits gut vorbereitet

## 🔍 Feedback und Empfehlungen für Sprint 2

### 1. Technische Entscheidungen - Klärungsbedarf

#### OTP-Implementierung
**Plan sagt:** "Django-OTP Integration (django-otp package)"

**Empfehlung:**
- `django-otp` ist primär für TOTP (Time-based OTP) wie Google Authenticator
- Für E-Mail-OTP ist eine **eigene Implementierung** sinnvoller:
  - Einfacher zu kontrollieren
  - Bessere Integration mit E-Mail-Whitelist
  - Mehr Flexibilität (OTP-Gültigkeit, Versand-Logik)

**Vorschlag:** Eigene OTP-Service-Klasse statt `django-otp` Package

#### JWT in Cookie vs. Session
**Plan sagt:** "Session-Management (JWT in Cookie)"

**Empfehlung:**
- Für Web-Anwendungen: **Django Sessions** sind einfacher und sicherer
- JWT in Cookie macht Sinn für:
  - API-Zugriff (Sprint 6)
  - Cross-Domain-Szenarien
- **Vorschlag:** 
  - Sprint 2: Django Sessions verwenden
  - Sprint 6: JWT für API einführen (djangorestframework-simplejwt)

### 2. Fehlende Dependencies

**Aktuell in requirements.txt:**
```
Django>=5.0,<6.0
psycopg2-binary>=2.9.0
python-dotenv>=1.0.0
docker>=7.0.0
paramiko>=3.4.0
```

**Für Sprint 2 benötigt:**
```python
# E-Mail-Versand
django-ses>=3.0.0  # ODER
# Für lokale Entwicklung/Testing:
django-sendmail-backend>=1.0.0  # ODER Standard SMTP

# Optional: Für erweiterte E-Mail-Funktionen
django-email-utils>=1.0.0
```

**Hinweis:** Django hat bereits eingebautes E-Mail-System (`django.core.mail`), zusätzliche Packages nur bei Bedarf.

### 3. Model-Ergänzungen

**Plan sagt:** "E-Mail-Whitelist System (Model: WhitelistedEmail)"

**Empfehlung - Erweiterte Struktur:**
```python
class WhitelistedEmail(models.Model):
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True)  # Optional: Notizen
    
    class Meta:
        verbose_name = 'Whitelisted E-Mail'
        verbose_name_plural = 'Whitelisted E-Mails'
```

### 4. Rollen-System - Klärung

**Plan sagt:** "Rollen-System (Admin, Benutzer) mit Django Permissions"

**Empfehlung:**
- Django hat bereits `is_staff` und `is_superuser` Flags
- Für einfaches Rollen-System reicht das aus
- **Erweiterung nur wenn nötig:**
  - `django-role-permissions` für komplexere Rollen
  - Oder eigenes `Role` Model mit ManyToMany zu User

**Vorschlag:** Erst Django Permissions nutzen, später erweitern falls nötig

### 5. Login-Flow - Detaillierung

**Empfehlung für Login-Flow:**

1. **E-Mail-Eingabe** (`/login/`)
   - Prüfe Whitelist
   - Generiere OTP (6-stellig, 10 Min Gültigkeit)
   - Versende E-Mail
   - Zeige OTP-Eingabe-Seite

2. **OTP-Eingabe** (`/login/verify/`)
   - Validiere OTP
   - Erstelle Session
   - Redirect zu Dashboard oder ursprünglich angeforderte Seite

3. **Logout** (`/logout/`)
   - Session löschen
   - Redirect zu Homepage

### 6. Sicherheits-Überlegungen

**Empfehlungen:**
- **Rate Limiting** für OTP-Versand (z.B. max 3 Versuche pro 15 Min)
- **OTP-Gültigkeit:** 10-15 Minuten
- **OTP-Versuche:** Max 3 Fehlversuche, dann neu generieren
- **Session-Timeout:** Konfigurierbar (Standard: 24 Stunden)
- **CSRF-Schutz:** Django hat bereits eingebaut

### 7. E-Mail-Konfiguration

**Plan sagt:** "OTP-Versand per SMTP konfigurieren"

**Empfehlung - Settings-Ergänzung:**
```python
# E-Mail-Konfiguration
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', '587'))
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True').lower() == 'true'
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')

# OTP-Konfiguration
OTP_LENGTH = 6
OTP_VALIDITY_MINUTES = 10
OTP_MAX_ATTEMPTS = 3
OTP_RATE_LIMIT_MINUTES = 15
```

### 8. Test-Strategie für Sprint 2

**Ergänzungen zu den geplanten Tests:**

**Unit Tests:**
- OTP-Generierung (Format, Länge)
- OTP-Validierung (Gültigkeit, Ablauf)
- Whitelist-Validierung (Case-insensitive)
- Rate-Limiting-Logik
- E-Mail-Template-Rendering

**Integration Tests:**
- Kompletter Login-Flow (E-Mail → OTP → Session)
- E-Mail-Versand (mit Mock)
- Session-Management
- Rollen-basierte Zugriffe

**E2E Tests:**
- Login-Prozess im Browser
- OTP-Eingabe
- Session-Persistenz
- Logout
- Geschützte Seiten-Zugriff

### 9. URL-Struktur Vorschlag

```python
urlpatterns = [
    path('login/', views.login_request, name='login'),
    path('login/verify/', views.login_verify, name='login_verify'),
    path('logout/', views.logout_view, name='logout'),
]
```

### 10. Admin-Interface Erweiterungen

**Für Sprint 2:**
- WhitelistedEmail Admin (Liste, Suche, Aktivierung/Deaktivierung)
- OTP-Logs (optional, für Debugging)
- User-Verwaltung erweitern (Rollen-Anzeige)

## 📋 Checkliste für Sprint 2 Start

- [ ] E-Mail-Backend konfigurieren (SMTP oder Test-Backend)
- [ ] OTP-Service implementieren
- [ ] WhitelistedEmail Model erstellen
- [ ] Login-Views erstellen
- [ ] Templates für Login/OTP erstellen
- [ ] Rate-Limiting implementieren
- [ ] Tests schreiben
- [ ] Admin-Interface erweitern
- [ ] Dokumentation aktualisieren

## 🚀 Empfohlene Reihenfolge für Sprint 2

1. **WhitelistedEmail Model** (Basis)
2. **OTP-Service** (Kern-Logik)
3. **E-Mail-Konfiguration** (Infrastruktur)
4. **Login-Views** (UI)
5. **Templates** (Frontend)
6. **Admin-Integration** (Verwaltung)
7. **Tests** (Qualitätssicherung)
8. **Dokumentation** (Wartbarkeit)

## ⚠️ Potenzielle Herausforderungen

1. **E-Mail-Versand in Entwicklung:**
   - Lösung: Console-Backend oder Mailtrap für Tests

2. **OTP-Speicherung:**
   - Lösung: Temporäres Model oder Redis (später)

3. **Session-Management:**
   - Lösung: Django Sessions sind ausreichend

4. **Rate-Limiting:**
   - Lösung: Eigene Middleware oder django-ratelimit

## 💡 Zusätzliche Empfehlungen

1. **Logging:** OTP-Versand und Login-Versuche loggen
2. **Monitoring:** Fehlgeschlagene Login-Versuche tracken
3. **User Experience:** Klare Fehlermeldungen bei OTP-Fehlern
4. **Accessibility:** Login-Formulare barrierefrei gestalten

---

**Fazit:** Der Plan ist solide, benötigt aber einige technische Klärungen. Die oben genannten Empfehlungen sollten vor Sprint 2 Start besprochen werden.
