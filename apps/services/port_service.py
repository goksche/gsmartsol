"""
Port-Management Service für automatische Port-Zuweisung.
"""
from django.db import transaction
from apps.models import App
from typing import Optional


class PortService:
    """Service für Port-Management und Zuweisung."""
    
    MIN_PORT = 8000
    MAX_PORT = 65535
    
    @classmethod
    def get_next_available_port(cls, exclude_app_id: Optional[int] = None) -> int:
        """
        Gibt den nächsten verfügbaren Port zurück.
        
        Args:
            exclude_app_id: App-ID die von der Suche ausgeschlossen werden soll
            
        Returns:
            Verfügbarer Port zwischen MIN_PORT und MAX_PORT
            
        Raises:
            RuntimeError: Wenn kein freier Port verfügbar ist
        """
        used_ports = set(
            App.objects.exclude(pk=exclude_app_id).values_list('port', flat=True)
        )
        
        # Starte bei MIN_PORT und suche nach verfügbarem Port
        for port in range(cls.MIN_PORT, cls.MAX_PORT + 1):
            if port not in used_ports:
                return port
        
        raise RuntimeError(f"Kein freier Port zwischen {cls.MIN_PORT} und {cls.MAX_PORT} verfügbar")
    
    @classmethod
    def is_port_available(cls, port: int, exclude_app_id: Optional[int] = None) -> bool:
        """
        Prüft ob ein Port verfügbar ist.
        
        Args:
            port: Zu prüfender Port
            exclude_app_id: App-ID die von der Prüfung ausgeschlossen werden soll
            
        Returns:
            True wenn Port verfügbar, sonst False
        """
        if port < cls.MIN_PORT or port > cls.MAX_PORT:
            return False
        
        queryset = App.objects.filter(port=port)
        if exclude_app_id:
            queryset = queryset.exclude(pk=exclude_app_id)
        
        return not queryset.exists()
    
    @classmethod
    def assign_port_to_app(cls, app: App) -> int:
        """
        Weist einer App automatisch einen Port zu.
        
        Args:
            app: App-Instanz der ein Port zugewiesen werden soll
            
        Returns:
            Zugewiesener Port
        """
        if app.port:
            # Port bereits vorhanden, prüfe ob verfügbar
            if cls.is_port_available(app.port, exclude_app_id=app.pk):
                return app.port
            else:
                # Port nicht verfügbar, weise neuen zu
                pass
        
        # Weise neuen Port zu
        port = cls.get_next_available_port(exclude_app_id=app.pk if app.pk else None)
        app.port = port
        return port
