"""
Service für Basis-Metriken (Uptime, Zugänglichkeit).
"""
from typing import Dict, Optional
from django.utils import timezone
from datetime import timedelta
from apps.models import App
from apps.services.docker_service import DockerService


class MetricsService:
    """Service für App-Metriken."""
    
    def __init__(self):
        """Initialisiert Docker-Service."""
        self.docker_service = DockerService()
    
    def get_app_metrics(self, app: App) -> Dict:
        """
        Gibt Basis-Metriken für eine App zurück.
        
        Args:
            app: App-Instanz
            
        Returns:
            Dictionary mit Metriken
        """
        metrics = {
            'status': app.status,
            'uptime': None,
            'accessibility': False,
            'container_exists': False,
        }
        
        # Prüfe ob Container existiert
        container_status = self.docker_service.get_container_status(app.container_name)
        if container_status is not None:
            metrics['container_exists'] = True
            metrics['accessibility'] = (container_status == 'running')
            
            # Berechne Uptime wenn Container läuft
            if container_status == 'running' and app.created_at:
                # Vereinfachte Uptime-Berechnung: Zeit seit Erstellung
                # In Produktion sollte dies basierend auf tatsächlichem Container-Start sein
                uptime_delta = timezone.now() - app.created_at
                metrics['uptime'] = self._format_uptime(uptime_delta)
        
        return metrics
    
    def _format_uptime(self, delta: timedelta) -> str:
        """
        Formatiert Uptime-Delta als lesbaren String.
        
        Args:
            delta: Timedelta
            
        Returns:
            Formatierter String (z.B. "2d 3h 15m")
        """
        total_seconds = int(delta.total_seconds())
        
        days = total_seconds // 86400
        hours = (total_seconds % 86400) // 3600
        minutes = (total_seconds % 3600) // 60
        
        parts = []
        if days > 0:
            parts.append(f"{days}d")
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0:
            parts.append(f"{minutes}m")
        
        if not parts:
            return "0m"
        
        return " ".join(parts)
