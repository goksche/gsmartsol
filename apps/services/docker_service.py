"""
Docker Service für Container-Management.
"""
import docker
import os
from django.conf import settings
from typing import Optional, Dict, Any


class DockerService:
    """Service für Docker-Operationen."""
    
    def __init__(self):
        """Initialisiert Docker-Client."""
        self.client = None
        self._connect()
    
    def _connect(self):
        """Stellt Verbindung zum Docker-Socket her."""
        try:
            # Prüfe ob Docker Socket existiert
            socket_path = settings.DOCKER_SOCKET_PATH
            if os.path.exists(socket_path):
                self.client = docker.DockerClient(base_url=f'unix://{socket_path}')
            else:
                # Fallback: Versuche Standard-Socket
                self.client = docker.from_env()
        except Exception as e:
            raise ConnectionError(f"Fehler beim Verbinden mit Docker: {e}")
    
    def is_connected(self) -> bool:
        """Prüft ob Verbindung zu Docker besteht."""
        try:
            if self.client:
                self.client.ping()
                return True
        except Exception:
            pass
        return False
    
    def get_container_status(self, container_name: str) -> Optional[str]:
        """
        Gibt den Status eines Containers zurück.
        
        Returns:
            'running', 'stopped', 'error' oder None wenn Container nicht existiert
        """
        try:
            container = self.client.containers.get(container_name)
            return container.status
        except docker.errors.NotFound:
            return None
        except Exception as e:
            return 'error'
    
    def list_containers(self, filters: Optional[Dict] = None) -> list:
        """Listet alle Container mit optionalen Filtern."""
        try:
            return self.client.containers.list(all=True, filters=filters or {})
        except Exception as e:
            raise RuntimeError(f"Fehler beim Auflisten der Container: {e}")
