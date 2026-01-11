"""
Unit Tests für Metrics Service.
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from datetime import timedelta
from django.utils import timezone
from apps.models import App
from apps.services.metrics_service import MetricsService

User = get_user_model()


class MetricsServiceTest(TestCase):
    """Tests für MetricsService."""
    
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
            created_by=self.user,
            status='running'
        )
        self.metrics_service = MetricsService()
    
    def test_get_app_metrics(self):
        """Test: get_app_metrics gibt Metriken zurück."""
        metrics = self.metrics_service.get_app_metrics(self.app)
        
        self.assertIn('status', metrics)
        self.assertIn('uptime', metrics)
        self.assertIn('accessibility', metrics)
        self.assertIn('container_exists', metrics)
        self.assertEqual(metrics['status'], 'running')
    
    def test_format_uptime(self):
        """Test: _format_uptime formatiert Timedelta korrekt."""
        # Test mit Tagen, Stunden und Minuten
        delta = timedelta(days=2, hours=3, minutes=15)
        formatted = self.metrics_service._format_uptime(delta)
        self.assertIn('2d', formatted)
        self.assertIn('3h', formatted)
        self.assertIn('15m', formatted)
        
        # Test mit nur Stunden und Minuten
        delta = timedelta(hours=5, minutes=30)
        formatted = self.metrics_service._format_uptime(delta)
        self.assertIn('5h', formatted)
        self.assertIn('30m', formatted)
        
        # Test mit nur Minuten
        delta = timedelta(minutes=45)
        formatted = self.metrics_service._format_uptime(delta)
        self.assertIn('45m', formatted)
        self.assertNotIn('h', formatted)
        self.assertNotIn('d', formatted)
        
        # Test mit Null
        delta = timedelta(seconds=0)
        formatted = self.metrics_service._format_uptime(delta)
        self.assertEqual(formatted, '0m')
