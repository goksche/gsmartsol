"""
Integration Tests für Dashboard.
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from apps.models import App
from apps.services.container_management_service import ContainerManagementService

User = get_user_model()


class DashboardIntegrationTest(TestCase):
    """Integration Tests für Dashboard-View."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            is_staff=True
        )
        self.app = App.objects.create(
            name='Test App',
            description='Test Beschreibung',
            container_name='gsmartsol-app-1',
            port=8001,
            created_by=self.user,
            status='running'
        )
    
    def test_dashboard_requires_login(self):
        """Test: Dashboard erfordert Login."""
        response = self.client.get('/dashboard/')
        self.assertRedirects(response, '/login/?next=/dashboard/')
    
    def test_dashboard_accessible_after_login(self):
        """Test: Dashboard ist nach Login erreichbar."""
        self.client.force_login(self.user)
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard')
        self.assertContains(response, 'Test App')
    
    def test_dashboard_shows_apps(self):
        """Test: Dashboard zeigt Apps an."""
        self.client.force_login(self.user)
        response = self.client.get('/dashboard/')
        self.assertContains(response, self.app.name)
        self.assertContains(response, self.app.description)
    
    def test_dashboard_shows_sprint_status(self):
        """Test: Dashboard zeigt Projektstatus an."""
        self.client.force_login(self.user)
        response = self.client.get('/dashboard/')
        self.assertContains(response, 'Projektstatus')
        self.assertContains(response, '%')
    
    def test_dashboard_filters_apps_by_permission(self):
        """Test: Dashboard filtert Apps basierend auf Berechtigungen."""
        # Normale Benutzer ohne Berechtigung
        regular_user = User.objects.create_user(
            username='regularuser',
            email='regular@example.com',
            password='testpass123',
            is_staff=False
        )
        
        self.client.force_login(regular_user)
        response = self.client.get('/dashboard/')
        # Normale Benutzer sehen keine Apps, wenn sie keine Berechtigung haben
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Keine Apps vorhanden')
    
    def test_dashboard_shows_app_metrics(self):
        """Test: Dashboard zeigt App-Metriken an."""
        self.client.force_login(self.user)
        response = self.client.get('/dashboard/')
        # Prüfe ob Metriken angezeigt werden
        self.assertContains(response, 'Container')
        self.assertContains(response, 'Zugänglich')
