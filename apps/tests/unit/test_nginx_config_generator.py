"""
Unit Tests für Nginx Config Generator Service.
"""
from django.test import TestCase
from apps.models import App, User
from apps.services.nginx_config_generator import NginxConfigGenerator


class NginxConfigGeneratorTest(TestCase):
    """Tests für Nginx Config Generator Service."""
    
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
            status='running'
        )
    
    def test_generate_location_block(self):
        """Test: Location-Block wird korrekt generiert."""
        location_block = NginxConfigGenerator.generate_location_block(self.app)
        
        self.assertIn(f"/App-{self.app.pk}", location_block)
        self.assertIn(f"app_{self.app.pk}", location_block)
        self.assertIn('proxy_pass', location_block)
        self.assertIn('proxy_set_header', location_block)
    
    def test_generate_upstream_block(self):
        """Test: Upstream-Block wird korrekt generiert."""
        upstream_block = NginxConfigGenerator.generate_upstream_block(self.app)
        
        self.assertIn(f"app_{self.app.pk}", upstream_block)
        self.assertIn(self.app.container_name, upstream_block)
        self.assertIn(str(self.app.port), upstream_block)
    
    def test_generate_upstream_config_for_apps(self):
        """Test: Upstream-Konfiguration für mehrere Apps."""
        apps = [self.app]
        config = NginxConfigGenerator.generate_upstream_config_for_apps(apps)
        
        self.assertIn(f"app_{self.app.pk}", config)
        self.assertIn('upstream', config)
    
    def test_generate_upstream_config_for_stopped_apps(self):
        """Test: Gestoppte Apps werden nicht in Upstream-Konfiguration aufgenommen."""
        self.app.status = 'stopped'
        self.app.save()
        
        apps = [self.app]
        config = NginxConfigGenerator.generate_upstream_config_for_apps(apps)
        
        self.assertEqual(config.strip(), "")
    
    def test_generate_location_config_for_apps(self):
        """Test: Location-Konfiguration für mehrere Apps."""
        apps = [self.app]
        config = NginxConfigGenerator.generate_location_config_for_apps(apps)
        
        self.assertIn(f"/App-{self.app.pk}", config)
        self.assertIn('location', config)