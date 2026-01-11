from django.db import models
from django.contrib.auth.models import AbstractUser, Permission
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Erweiterte User-Model mit zusätzlichen Feldern für die Plattform.
    """
    ROLE_ADMIN = 'admin'
    ROLE_USER = 'user'
    ROLE_CHOICES = [
        (ROLE_ADMIN, 'Administrator'),
        (ROLE_USER, 'Benutzer'),
    ]
    
    email = models.EmailField(unique=True, verbose_name='E-Mail')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Erstellt am')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Aktualisiert am')
    
    class Meta:
        verbose_name = 'Benutzer'
        verbose_name_plural = 'Benutzer'
        ordering = ['-created_at']
        permissions = [
            ('can_manage_apps', 'Kann Apps verwalten'),
            ('can_view_apps', 'Kann Apps anzeigen'),
            ('can_manage_users', 'Kann Benutzer verwalten'),
            ('can_manage_whitelist', 'Kann E-Mail-Whitelist verwalten'),
        ]
    
    def __str__(self):
        return self.username or self.email
    
    @property
    def role(self):
        """Gibt die Rolle des Benutzers zurück (admin oder user)."""
        if self.is_superuser or self.is_staff:
            return self.ROLE_ADMIN
        return self.ROLE_USER
    
    def is_admin(self):
        """Prüft ob der Benutzer ein Administrator ist."""
        return self.is_superuser or self.is_staff
    
    def is_regular_user(self):
        """Prüft ob der Benutzer ein normaler Benutzer ist."""
        return not self.is_admin()
    
    def has_app_permission(self, permission_codename):
        """
        Prüft ob der Benutzer eine spezifische App-Permission hat.
        
        Args:
            permission_codename: Code-Name der Permission (z.B. 'can_manage_apps')
        """
        if self.is_superuser:
            return True
        return self.has_perm(f'apps.{permission_codename}')


class App(models.Model):
    """
    Model für Container-Metadaten und App-Verwaltung.
    """
    STATUS_CHOICES = [
        ('stopped', 'Gestoppt'),
        ('running', 'Läuft'),
        ('error', 'Fehler'),
        ('starting', 'Startet'),
        ('stopping', 'Stoppt'),
    ]
    
    name = models.CharField(max_length=255, verbose_name='App-Name')
    description = models.TextField(blank=True, verbose_name='Beschreibung')
    image_name = models.CharField(max_length=255, blank=True, verbose_name='Docker Image Name')
    image_tag = models.CharField(max_length=100, default='latest', verbose_name='Docker Image Tag')
    container_name = models.CharField(max_length=255, unique=True, verbose_name='Container Name')
    port = models.IntegerField(
        unique=True,
        validators=[MinValueValidator(8000), MaxValueValidator(65535)],
        verbose_name='Port'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='stopped',
        verbose_name='Status'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_apps',
        verbose_name='Erstellt von'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Erstellt am')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Aktualisiert am')
    
    # Docker-spezifische Metadaten
    docker_network = models.CharField(max_length=255, blank=True, verbose_name='Docker Network')
    volume_name = models.CharField(max_length=255, blank=True, verbose_name='Volume Name')
    
    # Docker Image Upload
    docker_image_file = models.FileField(
        upload_to='docker_images/',
        blank=True,
        null=True,
        verbose_name='Docker Image Datei (tar)',
        help_text='Docker Image als tar-Archiv (max. 450MB)'
    )
    
    # Trivy Scanning Metadaten
    trivy_scan_status = models.CharField(
        max_length=30,
        choices=[
            ('not_scanned', 'Nicht gescannt'),
            ('scanning', 'Scan läuft'),
            ('passed', 'Scan erfolgreich'),
            ('failed', 'Scan fehlgeschlagen'),
            ('vulnerabilities_found', 'Schwachstellen gefunden'),
        ],
        default='not_scanned',
        verbose_name='Trivy Scan-Status'
    )
    trivy_scan_result = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Trivy Scan-Ergebnis'
    )
    trivy_scan_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Trivy Scan-Datum'
    )
    
    class Meta:
        verbose_name = 'App'
        verbose_name_plural = 'Apps'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.container_name})"
    
    def get_full_image_name(self):
        """Gibt den vollständigen Image-Namen zurück."""
        if self.image_name:
            return f"{self.image_name}:{self.image_tag}"
        return None
    
    def save(self, *args, **kwargs):
        """Automatische Container-Name-Generierung beim Erstellen."""
        if not self.pk and not self.container_name:
            # Generiere Container-Name basierend auf ID (wird nach save gesetzt)
            # Wir müssen das in der save-Methode des Admin-Forms handhaben
            pass
        super().save(*args, **kwargs)


class WhitelistedEmail(models.Model):
    """
    Model für E-Mail-Whitelist.
    Nur Benutzer mit whitelisted E-Mail-Adressen können sich registrieren/anmelden.
    """
    email = models.EmailField(unique=True, verbose_name='E-Mail-Adresse')
    is_active = models.BooleanField(default=True, verbose_name='Aktiv')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Erstellt am')
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='whitelisted_emails',
        verbose_name='Erstellt von'
    )
    notes = models.TextField(blank=True, verbose_name='Notizen')
    
    class Meta:
        verbose_name = 'Whitelisted E-Mail'
        verbose_name_plural = 'Whitelisted E-Mails'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.email
    
    @classmethod
    def is_email_whitelisted(cls, email):
        """Prüft ob eine E-Mail-Adresse whitelisted ist."""
        return cls.objects.filter(email__iexact=email, is_active=True).exists()
