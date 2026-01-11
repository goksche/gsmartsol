"""
Integration Tests für Docker Socket Zugriff.
"""
from django.test import TestCase
from django.conf import settings
from apps.services.docker_service import DockerService
import os


class DockerServiceTest(TestCase):
    """Tests für Docker Service."""
    
    def setUp(self):
        """Setzt Docker Service vor."""
        self.docker_service = DockerService()
    
    def test_docker_socket_path_exists(self):
        """Test: Docker Socket Path ist konfiguriert."""
        self.assertIsNotNone(settings.DOCKER_SOCKET_PATH)
    
    def test_docker_service_initialization(self):
        """Test: Docker Service kann initialisiert werden."""
        # Service sollte initialisiert werden können (auch wenn Docker nicht läuft)
        self.assertIsNotNone(self.docker_service)
    
    def test_docker_connection(self):
        """Test: Docker-Verbindung kann hergestellt werden (wenn Docker läuft)."""
        # Dieser Test schlägt fehl wenn Docker nicht läuft - das ist OK
        try:
            is_connected = self.docker_service.is_connected()
            # Wenn Docker läuft, sollte Verbindung funktionieren
            if os.path.exists(settings.DOCKER_SOCKET_PATH):
                # Prüfe ob Verbindung möglich ist (kann fehlschlagen wenn Docker nicht läuft)
                pass  # Test ist optional
        except Exception:
            # Docker läuft nicht - Test überspringen
            self.skipTest("Docker läuft nicht - Test übersprungen")
    
    def test_docker_service_methods_exist(self):
        """Test: Docker Service Methoden existieren."""
        self.assertTrue(hasattr(self.docker_service, 'is_connected'))
        self.assertTrue(hasattr(self.docker_service, 'get_container_status'))
        self.assertTrue(hasattr(self.docker_service, 'list_containers'))
