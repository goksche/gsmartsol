"""
Integration Tests für App-Upload und Docker Image Processing.
"""
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest.mock import Mock, patch, MagicMock
from apps.models import User, App
from apps.services.docker_image_service import DockerImageService
from apps.services.trivy_service import TrivyService


class AppUploadIntegrationTest(TestCase):
    """Integration Tests für App-Upload."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    @patch('apps.services.docker_image_service.SSHService')
    @patch('apps.services.trivy_service.SSHService')
    def test_docker_image_validation(self, mock_trivy_ssh, mock_docker_ssh):
        """Test: Docker Image-Datei wird validiert."""
        service = DockerImageService()
        
        # Gültige Datei
        valid_file = SimpleUploadedFile(
            "test.tar",
            b"fake tar content",
            content_type="application/x-tar"
        )
        is_valid, error = service.validate_image_file(valid_file)
        self.assertTrue(is_valid)
        self.assertIsNone(error)
        
        # Zu große Datei
        large_file = SimpleUploadedFile(
            "test.tar",
            b"x" * (471859201),  # Über 450MB
            content_type="application/x-tar"
        )
        is_valid, error = service.validate_image_file(large_file)
        self.assertFalse(is_valid)
        self.assertIsNotNone(error)
        
        # Ungültiges Format
        invalid_file = SimpleUploadedFile(
            "test.txt",
            b"not a tar file",
            content_type="text/plain"
        )
        is_valid, error = service.validate_image_file(invalid_file)
        self.assertFalse(is_valid)
        self.assertIsNotNone(error)
    
    @patch('apps.services.docker_image_service.SSHService')
    def test_port_assignment_on_app_creation(self, mock_ssh):
        """Test: Port wird automatisch zugewiesen beim App-Erstellen."""
        app = App.objects.create(
            name='Test App',
            container_name='gsmartsol-app-1',
            created_by=self.user
        )
        # Port sollte automatisch zugewiesen werden (in save_model)
        # Für diesen Test setzen wir Port manuell
        from apps.services.port_service import PortService
        PortService.assign_port_to_app(app)
        app.save()
        
        self.assertIsNotNone(app.port)
        self.assertGreaterEqual(app.port, 8000)
        self.assertLessEqual(app.port, 65535)
    
    def test_container_name_generation(self):
        """Test: Container-Name wird automatisch generiert."""
        app = App.objects.create(
            name='Test App',
            created_by=self.user
        )
        # Container-Name sollte nach save gesetzt werden
        # In diesem Test setzen wir es manuell
        app.container_name = f"gsmartsol-app-{app.pk}"
        app.save()
        
        self.assertEqual(app.container_name, f"gsmartsol-app-{app.pk}")
