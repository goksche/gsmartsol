from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Permission
from django.contrib import messages
from django.utils import timezone
from .models import User, App, WhitelistedEmail, Feedback
from .forms import AppAdminForm
from .services.port_service import PortService
from .services.docker_image_service import DockerImageService
from .services.trivy_service import TrivyService
from .services.container_management_service import ContainerManagementService


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Erweiterte User-Admin-Konfiguration."""
    list_display = ['username', 'email', 'is_staff', 'is_superuser', 'is_active', 'created_at']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'created_at']
    search_fields = ['username', 'email']
    readonly_fields = ['created_at', 'updated_at', 'date_joined', 'last_login']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Zusätzliche Informationen', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Setzt created_by beim Erstellen neuer Benutzer."""
        if not change:
            # Neuer Benutzer wird erstellt
            pass
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        """Optimiert Abfragen für Permissions."""
        qs = super().get_queryset(request)
        return qs.select_related()


@admin.register(App)
class AppAdmin(admin.ModelAdmin):
    """Admin-Interface für Apps."""
    form = AppAdminForm
    list_display = ['name', 'container_name', 'port', 'status', 'trivy_scan_status', 'created_by', 'created_at']
    list_filter = ['status', 'trivy_scan_status', 'created_at']
    search_fields = ['name', 'container_name', 'image_name']
    readonly_fields = ['created_at', 'updated_at', 'trivy_scan_result', 'trivy_scan_date']
    actions = ['start_containers', 'stop_containers', 'update_container_status']
    
    fieldsets = (
        ('Grundinformationen', {
            'fields': ('name', 'description', 'created_by')
        }),
        ('Docker Image Upload', {
            'fields': ('docker_image_file',),
            'description': 'Laden Sie ein Docker Image als tar-Archiv hoch (max. 450MB). Das Image wird automatisch gescannt und in Docker geladen.'
        }),
        ('Docker-Konfiguration', {
            'fields': ('image_name', 'image_tag', 'container_name', 'port', 'status')
        }),
        ('Docker-Infrastruktur', {
            'fields': ('docker_network', 'volume_name')
        }),
        ('Resource Limits', {
            'fields': ('cpu_limit', 'memory_limit_mb', 'disk_limit_gb'),
            'description': 'Ressourcenlimits für den Container (Admin-konfigurierbar)'
        }),
        ('Trivy Scanning', {
            'fields': ('trivy_scan_status', 'trivy_scan_result', 'trivy_scan_date')
        }),
        ('Zeitstempel', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """
        Verarbeitet App-Speicherung mit Docker Image Upload, Scanning und Loading.
        """
        is_new = not change
        
        # Setze created_by beim Erstellen
        if is_new:
            obj.created_by = request.user
        
        # Auto-generiere container_name beim Erstellen
        if is_new and not obj.container_name:
            # Container-Name wird nach dem Save gesetzt (benötigt ID)
            pass
        
        # Auto-weise Port zu wenn nicht vorhanden
        if not obj.port:
            try:
                obj.port = PortService.get_next_available_port(exclude_app_id=obj.pk if obj.pk else None)
            except RuntimeError as e:
                messages.error(request, f"Fehler bei Port-Zuweisung: {str(e)}")
        
        # Prüfe ob neue Datei hochgeladen wurde (über request.FILES)
        file_uploaded = 'docker_image_file' in request.FILES
        
        # Speichere zuerst, um ID zu erhalten
        super().save_model(request, obj, form, change)
        
        # Setze Container-Name nach dem ersten Save (wenn noch nicht gesetzt)
        if not obj.container_name:
            obj.container_name = f"gsmartsol-app-{obj.pk}"
            obj.save(update_fields=['container_name'])
        
        # Verarbeite Docker Image Upload (wenn neue Datei hochgeladen wurde)
        if file_uploaded and obj.docker_image_file:
            try:
                docker_image_service = DockerImageService()
                trivy_service = TrivyService()
                
                # Validiere Image-Datei
                is_valid, error_msg = docker_image_service.validate_image_file(obj.docker_image_file)
                if not is_valid:
                    messages.error(request, f"Image-Validierung fehlgeschlagen: {error_msg}")
                    obj.trivy_scan_status = 'failed'
                    obj.save(update_fields=['trivy_scan_status'])
                    return
                
                # Setze Scan-Status auf "scanning"
                obj.trivy_scan_status = 'scanning'
                obj.save(update_fields=['trivy_scan_status'])
                
                # Lade Image auf Server hoch
                success, server_path, error_msg = docker_image_service.upload_image_to_server(
                    obj.docker_image_file, obj.pk
                )
                if not success:
                    messages.error(request, f"Upload fehlgeschlagen: {error_msg}")
                    obj.trivy_scan_status = 'failed'
                    obj.save(update_fields=['trivy_scan_status'])
                    return
                
                # Führe Trivy-Scan durch
                scan_result = trivy_service.scan_image_file(server_path, obj.name)
                
                # Speichere Scan-Ergebnis
                obj.trivy_scan_result = scan_result
                obj.trivy_scan_date = timezone.now()
                
                if scan_result.get('success'):
                    if scan_result.get('has_critical_or_high', False):
                        obj.trivy_scan_status = 'vulnerabilities_found'
                        messages.warning(
                            request,
                            f"Trivy-Scan abgeschlossen: {scan_result.get('summary', 'Schwachstellen gefunden')}"
                        )
                    else:
                        obj.trivy_scan_status = 'passed'
                        messages.success(
                            request,
                            f"Trivy-Scan abgeschlossen: {scan_result.get('summary', 'Scan erfolgreich')}"
                        )
                    
                    # Lade Image in Docker
                    load_success, image_name, load_error = docker_image_service.load_image_in_docker(server_path)
                    if load_success:
                        # Extrahiere Image-Name und Tag aus docker load Output
                        if ':' in image_name:
                            parts = image_name.rsplit(':', 1)
                            obj.image_name = parts[0]
                            obj.image_tag = parts[1] if len(parts) > 1 else 'latest'
                        else:
                            obj.image_name = image_name
                            obj.image_tag = 'latest'
                        
                        messages.success(request, f"Docker Image erfolgreich geladen: {image_name}")
                    else:
                        messages.error(request, f"Docker Image Loading fehlgeschlagen: {load_error}")
                    
                    # Lösche temporäre Datei vom Server
                    docker_image_service.delete_image_file(server_path)
                else:
                    obj.trivy_scan_status = 'failed'
                    messages.error(request, f"Trivy-Scan fehlgeschlagen: {scan_result.get('error', 'Unbekannter Fehler')}")
                
                # Speichere App mit Scan-Ergebnissen
                obj.save()
                
            except Exception as e:
                messages.error(request, f"Fehler beim Verarbeiten des Docker Images: {str(e)}")
                obj.trivy_scan_status = 'failed'
                obj.save(update_fields=['trivy_scan_status'])
    
    def start_containers(self, request, queryset):
        """Startet Container für ausgewählte Apps."""
        container_service = ContainerManagementService()
        success_count = 0
        error_count = 0
        
        for app in queryset:
            if not app.image_name:
                messages.warning(request, f"App '{app.name}' hat kein Docker Image konfiguriert")
                error_count += 1
                continue
            
            success, error_msg = container_service.start_container(app)
            if success:
                success_count += 1
                messages.success(request, f"Container für '{app.name}' erfolgreich gestartet")
            else:
                error_count += 1
                messages.error(request, f"Fehler beim Starten von '{app.name}': {error_msg}")
        
        if success_count > 0:
            messages.success(request, f"{success_count} Container erfolgreich gestartet")
        if error_count > 0:
            messages.error(request, f"{error_count} Container konnten nicht gestartet werden")
    
    start_containers.short_description = "Starte Container für ausgewählte Apps"
    
    def stop_containers(self, request, queryset):
        """Stoppt Container für ausgewählte Apps."""
        container_service = ContainerManagementService()
        success_count = 0
        error_count = 0
        
        for app in queryset:
            success, error_msg = container_service.stop_container(app)
            if success:
                success_count += 1
                messages.success(request, f"Container für '{app.name}' erfolgreich gestoppt")
            else:
                error_count += 1
                messages.error(request, f"Fehler beim Stoppen von '{app.name}': {error_msg}")
        
        if success_count > 0:
            messages.success(request, f"{success_count} Container erfolgreich gestoppt")
        if error_count > 0:
            messages.error(request, f"{error_count} Container konnten nicht gestoppt werden")
    
    stop_containers.short_description = "Stoppe Container für ausgewählte Apps"
    
    def update_container_status(self, request, queryset):
        """Aktualisiert Container-Status für ausgewählte Apps."""
        container_service = ContainerManagementService()
        updated_count = 0
        
        for app in queryset:
            if container_service.update_container_status(app):
                updated_count += 1
        
        messages.success(request, f"Status für {updated_count} Apps aktualisiert")
    
    update_container_status.short_description = "Aktualisiere Container-Status"


@admin.register(WhitelistedEmail)
class WhitelistedEmailAdmin(admin.ModelAdmin):
    """Admin-Interface für Whitelisted E-Mails."""
    list_display = ['email', 'is_active', 'created_by', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['email', 'notes']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('E-Mail-Informationen', {
            'fields': ('email', 'is_active')
        }),
        ('Metadaten', {
            'fields': ('created_by', 'created_at', 'notes')
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Setzt created_by automatisch beim Erstellen."""
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    """Admin-Interface für Feedback."""
    list_display = ['app', 'user', 'category', 'rating', 'created_at']
    list_filter = ['category', 'rating', 'created_at', 'app']
    search_fields = ['comment', 'user__email', 'app__name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Feedback-Informationen', {
            'fields': ('app', 'user', 'category', 'comment', 'rating')
        }),
        ('Zeitstempel', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def get_queryset(self, request):
        """Optimiert Abfragen für Feedback-Liste."""
        qs = super().get_queryset(request)
        return qs.select_related('app', 'user')
