"""
Unit Tests für Container Management Service.
"""
from django.test import TestCase
from unittest.mock import Mock, patch, MagicMock
from apps.models import App, User
from apps.services.container_management_service import ContainerManagementService


class ContainerManagementServiceTest(TestCase):
    """Tests für Container Management Service."""
    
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
            container_name='gsmartsol-app-1',
            port=8001,
            image_name='test-image',
            image_tag='latest',
            created_by=self.user,
            cpu_limit=1.0,
            memory_limit_mb=512,
            disk_limit_gb=10
        )
    
    @patch('apps.services.container_management_service.SSHService')
    @patch('apps.services.container_management_service.DockerService')
    def test_start_container_success(self, mock_docker_service, mock_ssh_service):
        """Test: Container erfolgreich starten."""
        # Mock Services
        mock_docker = Mock()
        mock_docker.create_network.return_value = (True, "")
        mock_docker.create_volume.return_value = (True, "")
        mock_docker.get_container_status.return_value = 'running'
        mock_docker_service.return_value = mock_docker
        
        mock_ssh = Mock()
        mock_ssh.execute_command.return_value = (True, "", "")
        mock_ssh.upload_file.return_value = (True, "")
        mock_ssh_service.return_value = mock_ssh
        
        service = ContainerManagementService()
        service.docker_service = mock_docker
        service.ssh_service = mock_ssh
        
        success, error = service.start_container(self.app)
        
        self.assertTrue(success)
        self.app.refresh_from_db()
        self.assertEqual(self.app.status, 'running')
    
    def test_start_container_no_image(self):
        """Test: Fehler wenn kein Image konfiguriert."""
        self.app.image_name = ''
        self.app.save()
        
        service = ContainerManagementService()
        success, error = service.start_container(self.app)
        
        self.assertFalse(success)
        self.assertIn("Kein Docker Image", error)
    
    @patch('apps.services.container_management_service.SSHService')
    @patch('apps.services.container_management_service.DockerService')
    def test_stop_container_success(self, mock_docker_service, mock_ssh_service):
        """Test: Container erfolgreich stoppen."""
        self.app.status = 'running'
        self.app.save()
        
        # Mock Services
        mock_docker = Mock()
        mock_docker.stop_container.return_value = (True, "")
        mock_docker_service.return_value = mock_docker
        
        mock_ssh = Mock()
        mock_ssh.execute_command.return_value = (True, "", "")
        mock_ssh.upload_file.return_value = (True, "")
        mock_ssh_service.return_value = mock_ssh
        
        service = ContainerManagementService()
        service.docker_service = mock_docker
        service.ssh_service = mock_ssh
        
        success, error = service.stop_container(self.app)
        
        self.assertTrue(success)
        self.app.refresh_from_db()
        self.assertEqual(self.app.status, 'stopped')
    
    @patch('apps.services.container_management_service.SSHService')
    @patch('apps.services.container_management_service.DockerService')
    def test_update_container_status(self, mock_docker_service, mock_ssh_service):
        """Test: Container-Status aktualisieren."""
        # Mock Services
        mock_docker = Mock()
        mock_docker.get_container_status.return_value = 'running'
        mock_docker_service.return_value = mock_docker
        
        service = ContainerManagementService()
        service.docker_service = mock_docker
        
        self.app.status = 'stopped'
        self.app.save()
        
        result = service.update_container_status(self.app)
        
        self.assertTrue(result)
        self.app.refresh_from_db()
        self.assertEqual(self.app.status, 'running')