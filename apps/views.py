from django.shortcuts import render
from apps.services.sprint_status import SprintStatusService


def home(request):
    """Homepage mit Sprint-Status."""
    status_service = SprintStatusService()
    context = {
        'sprint_status': status_service.get_current_sprint_status(),
        'all_sprints': status_service.get_all_sprints_status(),
        'overall_progress': status_service.get_overall_progress(),
    }
    return render(request, 'home.html', context)
