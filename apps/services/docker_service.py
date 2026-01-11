"""
Docker Service für Container-Management.
"""
import docker
import os
from django.conf import settings
from typing import Optional, Dict, Any, Tuple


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
    
    def start_container(self, container_name: str) -> Tuple[bool, str]:
        """
        Startet einen Container.
        
        Args:
            container_name: Name des Containers
            
        Returns:
            Tuple (success, error_message)
        """
        try:
            container = self.client.containers.get(container_name)
            container.start()
            return True, ""
        except docker.errors.NotFound:
            return False, f"Container '{container_name}' nicht gefunden"
        except docker.errors.APIError as e:
            return False, f"Fehler beim Starten: {str(e)}"
        except Exception as e:
            return False, f"Unerwarteter Fehler: {str(e)}"
    
    def stop_container(self, container_name: str, timeout: int = 10) -> Tuple[bool, str]:
        """
        Stoppt einen Container.
        
        Args:
            container_name: Name des Containers
            timeout: Timeout in Sekunden
            
        Returns:
            Tuple (success, error_message)
        """
        try:
            container = self.client.containers.get(container_name)
            container.stop(timeout=timeout)
            return True, ""
        except docker.errors.NotFound:
            return False, f"Container '{container_name}' nicht gefunden"
        except docker.errors.APIError as e:
            return False, f"Fehler beim Stoppen: {str(e)}"
        except Exception as e:
            return False, f"Unerwarteter Fehler: {str(e)}"
    
    def remove_container(self, container_name: str, force: bool = False) -> Tuple[bool, str]:
        """
        Entfernt einen Container.
        
        Args:
            container_name: Name des Containers
            force: Erzwinge Entfernung auch wenn Container läuft
            
        Returns:
            Tuple (success, error_message)
        """
        try:
            container = self.client.containers.get(container_name)
            container.remove(force=force)
            return True, ""
        except docker.errors.NotFound:
            return False, f"Container '{container_name}' nicht gefunden"
        except docker.errors.APIError as e:
            return False, f"Fehler beim Entfernen: {str(e)}"
        except Exception as e:
            return False, f"Unerwarteter Fehler: {str(e)}"
    
    def create_network(self, network_name: str, driver: str = 'bridge') -> Tuple[bool, str]:
        """
        Erstellt ein Docker-Netzwerk.
        
        Args:
            network_name: Name des Netzwerks
            driver: Netzwerk-Treiber (default: bridge)
            
        Returns:
            Tuple (success, error_message)
        """
        try:
            # Prüfe ob Netzwerk bereits existiert
            try:
                existing_network = self.client.networks.get(network_name)
                return True, "Netzwerk existiert bereits"
            except docker.errors.NotFound:
                pass
            
            # Erstelle neues Netzwerk
            self.client.networks.create(
                name=network_name,
                driver=driver
            )
            return True, ""
        except docker.errors.APIError as e:
            return False, f"Fehler beim Erstellen des Netzwerks: {str(e)}"
        except Exception as e:
            return False, f"Unerwarteter Fehler: {str(e)}"
    
    def remove_network(self, network_name: str) -> Tuple[bool, str]:
        """
        Entfernt ein Docker-Netzwerk.
        
        Args:
            network_name: Name des Netzwerks
            
        Returns:
            Tuple (success, error_message)
        """
        try:
            network = self.client.networks.get(network_name)
            network.remove()
            return True, ""
        except docker.errors.NotFound:
            return False, f"Netzwerk '{network_name}' nicht gefunden"
        except docker.errors.APIError as e:
            return False, f"Fehler beim Entfernen des Netzwerks: {str(e)}"
        except Exception as e:
            return False, f"Unerwarteter Fehler: {str(e)}"
    
    def create_volume(self, volume_name: str) -> Tuple[bool, str]:
        """
        Erstellt ein Docker-Volume.
        
        Args:
            volume_name: Name des Volumes
            
        Returns:
            Tuple (success, error_message)
        """
        try:
            # Prüfe ob Volume bereits existiert
            try:
                existing_volume = self.client.volumes.get(volume_name)
                return True, "Volume existiert bereits"
            except docker.errors.NotFound:
                pass
            
            # Erstelle neues Volume
            self.client.volumes.create(name=volume_name)
            return True, ""
        except docker.errors.APIError as e:
            return False, f"Fehler beim Erstellen des Volumes: {str(e)}"
        except Exception as e:
            return False, f"Unerwarteter Fehler: {str(e)}"
    
    def remove_volume(self, volume_name: str) -> Tuple[bool, str]:
        """
        Entfernt ein Docker-Volume.
        
        Args:
            volume_name: Name des Volumes
            
        Returns:
            Tuple (success, error_message)
        """
        try:
            volume = self.client.volumes.get(volume_name)
            volume.remove()
            return True, ""
        except docker.errors.NotFound:
            return False, f"Volume '{volume_name}' nicht gefunden"
        except docker.errors.APIError as e:
            return False, f"Fehler beim Entfernen des Volumes: {str(e)}"
        except Exception as e:
            return False, f"Unerwarteter Fehler: {str(e)}"
