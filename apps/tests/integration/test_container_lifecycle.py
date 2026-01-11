"""
Integration Tests für Container Lifecycle Management.
"""
from django.test import TestCase
from apps.models import App, User
from apps.services.docker_service import DockerService
from apps.services.container_management_service import ContainerManagementService


class ContainerLifecycleTest(TestCase):
    """Integration Tests für Container Lifecycle."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.app = App.objects.create(
            name='Test App',
            description='Test Beschreibung',
            container_name='gsmartsol-app-test-1',
            port=8001,
            image_name='nginx:alpine',  # Verwende ein bekanntes Image für Tests
            image_tag='latest',
            created_by=self.user,
            cpu_limit=0.5,
            memory_limit_mb=128,
            disk_limit_gb=1
        )
    
    def test_docker_service_connection(self):
        """Test: Docker Service Verbindung."""
        docker_service = DockerService()
        # Test kann fehlschlagen wenn Docker nicht läuft - das ist OK
        try:
            is_connected = docker_service.is_connected()
            # Wenn Docker läuft, sollte Verbindung funktionieren
            if not is_connected:
                self.skipTest("Docker läuft nicht - Test übersprungen")
        except Exception:
            self.skipTest("Docker läuft nicht - Test übersprungen")
    
    def test_docker_service_create_network(self):
        """Test: Netzwerk erstellen."""
        docker_service = DockerService()
        
        try:
            is_connected = docker_service.is_connected()
            if not is_connected:
                self.skipTest("Docker läuft nicht - Test übersprungen")
        except Exception:
            self.skipTest("Docker läuft nicht - Test übersprungen")
        
        network_name = 'gsmartsol-test-network'
        success, error = docker_service.create_network(network_name)
        
        # Netzwerk sollte erstellt werden können (oder bereits existieren)
        self.assertTrue(success or "existiert bereits" in error)
        
        # Cleanup
        docker_service.remove_network(network_name)
    
    def test_docker_service_create_volume(self):
        """Test: Volume erstellen."""
        docker_service = DockerService()
        
        try:
            is_connected = docker_service.is_connected()
            if not is_connected:
                self.skipTest("Docker läuft nicht - Test übersprungen")
        except Exception:
            self.skipTest("Docker läuft nicht - Test übersprungen")
        
        volume_name = 'gsmartsol-test-volume'
        success, error = docker_service.create_volume(volume_name)
        
        # Volume sollte erstellt werden können (oder bereits existieren)
        self.assertTrue(success or "existiert bereits" in error)
        
        # Cleanup
        docker_service.remove_volume(volume_name)
    
    def test_container_status_tracking(self):
        """Test: Container-Status-Tracking."""
        docker_service = DockerService()
        
        try:
            is_connected = docker_service.is_connected()
            if not is_connected:
                self.skipTest("Docker läuft nicht - Test übersprungen")
        except Exception:
            self.skipTest("Docker läuft nicht - Test übersprungen")
        
        # Prüfe Status eines nicht existierenden Containers
        status = docker_service.get_container_status('non-existent-container')
        self.assertIsNone(status)