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
    
    # Resource Limits (Admin-konfigurierbar)
    cpu_limit = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=1.0,
        validators=[MinValueValidator(0.1)],
        verbose_name='CPU Limit',
        help_text='CPU-Limit in Cores (z.B. 1.0 = 1 Core, 0.5 = halber Core)'
    )
    memory_limit_mb = models.IntegerField(
        default=512,
        validators=[MinValueValidator(64)],
        verbose_name='Memory Limit (MB)',
        help_text='Speicherlimit in Megabyte'
    )
    disk_limit_gb = models.IntegerField(
        default=10,
        validators=[MinValueValidator(1)],
        verbose_name='Disk Limit (GB)',
        help_text='Speicherplatzlimit in Gigabyte'
    )
    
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


class Feedback(models.Model):
    """
    Model für Feedback von Benutzern zu Apps.
    """
    CATEGORY_BUG = 'bug_report'
    CATEGORY_IMPROVEMENT = 'improvement'
    CATEGORY_DESIGN = 'design'
    CATEGORY_RATING = 'rating'
    
    CATEGORY_CHOICES = [
        (CATEGORY_BUG, 'Bug-Report'),
        (CATEGORY_IMPROVEMENT, 'Verbesserung'),
        (CATEGORY_DESIGN, 'Design'),
        (CATEGORY_RATING, 'Bewertung'),
    ]
    
    app = models.ForeignKey(
        App,
        on_delete=models.CASCADE,
        related_name='feedbacks',
        verbose_name='App'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='feedbacks',
        verbose_name='Benutzer'
    )
    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default=CATEGORY_RATING,
        verbose_name='Kategorie'
    )
    comment = models.TextField(verbose_name='Kommentar')
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True,
        verbose_name='Sterne-Bewertung',
        help_text='Bewertung von 1 bis 5 Sternen'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Erstellt am')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Aktualisiert am')
    
    class Meta:
        verbose_name = 'Feedback'
        verbose_name_plural = 'Feedbacks'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['app', 'created_at']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['category']),
        ]
    
    def __str__(self):
        return f"Feedback für {self.app.name} von {self.user.email} ({self.category})"
    
    def clean(self):
        """Validierung: Rating ist optional, aber wenn vorhanden muss es zwischen 1-5 sein."""
        super().clean()
        if self.rating is not None:
            if self.rating < 1 or self.rating > 5:
                raise ValidationError({'rating': 'Bewertung muss zwischen 1 und 5 Sternen liegen.'})
