"""
Unit Tests für Compose Generator Service.
"""
from django.test import TestCase
from apps.models import App, User
from apps.services.compose_generator import ComposeGenerator
import yaml


class ComposeGeneratorTest(TestCase):
    """Tests für Compose Generator Service."""
    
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
    
    def test_generate_compose_content(self):
        """Test: Docker Compose YAML wird korrekt generiert."""
        compose_content = ComposeGenerator.generate_compose_content(self.app)
        
        # Prüfe ob YAML gültig ist
        compose_dict = yaml.safe_load(compose_content)
        self.assertIsNotNone(compose_dict)
        
        # Prüfe Struktur
        self.assertIn('version', compose_dict)
        self.assertIn('services', compose_dict)
        self.assertIn('networks', compose_dict)
        self.assertIn('volumes', compose_dict)
        
        # Prüfe Service-Konfiguration
        service = compose_dict['services']['app']
        self.assertEqual(service['container_name'], self.app.container_name)
        self.assertEqual(service['image'], f"{self.app.image_name}:{self.app.image_tag}")
        self.assertIn('deploy', service)
        self.assertIn('resources', service['deploy'])
    
    def test_generate_compose_content_without_image(self):
        """Test: Fehler wenn kein Image konfiguriert."""
        self.app.image_name = ''
        self.app.save()
        
        with self.assertRaises(ValueError):
            ComposeGenerator.generate_compose_content(self.app)
    
    def test_generate_compose_file_path(self):
        """Test: Compose-Datei-Pfad wird korrekt generiert."""
        path = ComposeGenerator.generate_compose_file_path(self.app)
        self.assertIn(f"app-{self.app.pk}", path)
        self.assertTrue(path.endswith('docker-compose.yml'))