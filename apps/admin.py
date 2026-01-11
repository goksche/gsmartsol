from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Permission
from .models import User, App, WhitelistedEmail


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
    list_display = ['name', 'container_name', 'port', 'status', 'created_by', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'container_name', 'image_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Grundinformationen', {
            'fields': ('name', 'description', 'created_by')
        }),
        ('Docker-Konfiguration', {
            'fields': ('image_name', 'image_tag', 'container_name', 'port', 'status')
        }),
        ('Docker-Infrastruktur', {
            'fields': ('docker_network', 'volume_name')
        }),
        ('Zeitstempel', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Setzt created_by automatisch beim Erstellen."""
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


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
