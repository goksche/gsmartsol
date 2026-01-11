from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from apps.models import App
from apps.services.sprint_status import SprintStatusService
from apps.services.metrics_service import MetricsService
from apps.services.container_management_service import ContainerManagementService


def home(request):
    """Homepage mit Sprint-Status."""
    status_service = SprintStatusService()
    context = {
        'sprint_status': status_service.get_current_sprint_status(),
        'all_sprints': status_service.get_all_sprints_status(),
        'overall_progress': status_service.get_overall_progress(),
        'detailed_progress': status_service.get_detailed_progress(),
    }
    return render(request, 'home.html', context)


@login_required
def dashboard(request):
    """
    Dashboard-View mit App-Kacheln und Status-Anzeige.
    
    Zeigt nur Apps an, die der Benutzer sehen darf (basierend auf Berechtigungen).
    """
    # Prüfe Berechtigung: Kann der Benutzer Apps anzeigen?
    if not request.user.is_authenticated:
        from django.contrib.auth.views import redirect_to_login
        return redirect_to_login(request.get_full_path())
    
    # Hole alle Apps, die der Benutzer sehen darf
    # Admins sehen alle Apps, normale Benutzer nur wenn sie 'can_view_apps' Permission haben
    if request.user.is_admin() or request.user.has_app_permission('can_view_apps'):
        apps = App.objects.all().order_by('-created_at')
    else:
        # Normale Benutzer sehen keine Apps (oder nur ihre eigenen, falls gewünscht)
        apps = App.objects.none()
    
    # Aktualisiere Container-Status für alle Apps
    container_service = ContainerManagementService()
    metrics_service = MetricsService()
    
    apps_with_metrics = []
    for app in apps:
        # Aktualisiere Status basierend auf tatsächlichem Container-Status
        container_service.update_container_status(app)
        
        # Hole Metriken
        metrics = metrics_service.get_app_metrics(app)
        
        apps_with_metrics.append({
            'app': app,
            'metrics': metrics,
        })
    
    # Hole Sprint-Status für Dashboard-Anzeige
    status_service = SprintStatusService()
    
    context = {
        'apps': apps_with_metrics,
        'sprint_status': status_service.get_current_sprint_status(),
        'overall_progress': status_service.get_overall_progress(),
        'is_admin': request.user.is_admin(),
    }
    
    return render(request, 'dashboard.html', context)
