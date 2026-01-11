"""
E2E Tests für Container Management.
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.models import App
from apps.services.container_management_service import ContainerManagementService


User = get_user_model()


class ContainerManagementE2ETest(TestCase):
    """E2E Tests für Container Management."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            is_staff=True,
            is_superuser=True
        )
        self.app = App.objects.create(
            name='Test App',
            description='Test Beschreibung',
            container_name='gsmartsol-app-e2e-test',
            port=8001,
            image_name='nginx:alpine',
            image_tag='latest',
            created_by=self.user,
            cpu_limit=0.5,
            memory_limit_mb=128,
            disk_limit_gb=1
        )
    
    def test_container_management_service_initialization(self):
        """Test: Container Management Service kann initialisiert werden."""
        service = ContainerManagementService()
        self.assertIsNotNone(service)
        self.assertIsNotNone(service.docker_service)
        self.assertIsNotNone(service.ssh_service)
    
    def test_app_model_with_resource_limits(self):
        """Test: App Model mit Resource Limits."""
        self.assertEqual(self.app.cpu_limit, 0.5)
        self.assertEqual(self.app.memory_limit_mb, 128)
        self.assertEqual(self.app.disk_limit_gb, 1)
    
    def test_app_status_choices(self):
        """Test: App Status Choices."""
        status_choices = [choice[0] for choice in App.STATUS_CHOICES]
        self.assertIn('stopped', status_choices)
        self.assertIn('running', status_choices)
        self.assertIn('error', status_choices)
        self.assertIn('starting', status_choices)
        self.assertIn('stopping', status_choices)