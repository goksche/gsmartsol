"""
E2E Tests für Dashboard.
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from apps.models import App

User = get_user_model()


class DashboardE2ETest(TestCase):
    """E2E Tests für Dashboard-Funktionalität."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='testpass123',
            is_staff=True,
            is_superuser=True
        )
        self.regular_user = User.objects.create_user(
            username='regular',
            email='regular@example.com',
            password='testpass123',
            is_staff=False
        )
        self.app1 = App.objects.create(
            name='App 1',
            description='Erste Test-App',
            container_name='gsmartsol-app-1',
            port=8001,
            created_by=self.admin_user,
            status='running'
        )
        self.app2 = App.objects.create(
            name='App 2',
            description='Zweite Test-App',
            container_name='gsmartsol-app-2',
            port=8002,
            created_by=self.admin_user,
            status='stopped'
        )
    
    def test_complete_dashboard_flow(self):
        """Test: Kompletter Dashboard-Workflow."""
        # 1. Nicht eingeloggte Benutzer werden zum Login weitergeleitet
        response = self.client.get('/dashboard/')
        self.assertRedirects(response, '/login/?next=/dashboard/')
        
        # 2. Admin kann sich einloggen und Dashboard sehen
        self.client.force_login(self.admin_user)
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 200)
        
        # 3. Dashboard zeigt alle Apps an
        self.assertContains(response, 'App 1')
        self.assertContains(response, 'App 2')
        self.assertContains(response, 'running')
        self.assertContains(response, 'stopped')
        
        # 4. Dashboard zeigt Projektstatus an
        self.assertContains(response, 'Projektstatus')
        self.assertContains(response, 'Gesamtfortschritt')
        
        # 5. Dashboard zeigt App-Metriken
        self.assertContains(response, 'Container')
        self.assertContains(response, 'Zugänglich')
        self.assertContains(response, 'Port')
    
    def test_dashboard_navigation(self):
        """Test: Navigation zwischen Seiten funktioniert."""
        self.client.force_login(self.admin_user)
        
        # Von Homepage zu Dashboard
        response = self.client.get('/')
        self.assertContains(response, 'Dashboard')
        
        # Dashboard sollte Navigation haben
        response = self.client.get('/dashboard/')
        self.assertContains(response, 'Home')
        self.assertContains(response, 'Admin')
    
    def test_dashboard_empty_state(self):
        """Test: Dashboard zeigt leeren Zustand wenn keine Apps vorhanden."""
        # Erstelle Benutzer ohne Apps
        empty_user = User.objects.create_user(
            username='empty',
            email='empty@example.com',
            password='testpass123',
            is_staff=True,
            is_superuser=True
        )
        
        # Lösche alle Apps
        App.objects.all().delete()
        
        self.client.force_login(empty_user)
        response = self.client.get('/dashboard/')
        
        self.assertContains(response, 'Keine Apps vorhanden')
        self.assertContains(response, 'App erstellen')
    
    def test_dashboard_status_display(self):
        """Test: Dashboard zeigt Container-Status korrekt an."""
        self.client.force_login(self.admin_user)
        response = self.client.get('/dashboard/')
        
        # Prüfe Status-Badges
        self.assertContains(response, 'running')
        self.assertContains(response, 'stopped')
        
        # Prüfe Status-spezifische Anzeigen
        self.assertContains(response, 'Läuft')
        self.assertContains(response, 'Gestoppt')
    
    def test_dashboard_app_links(self):
        """Test: Dashboard zeigt Links zu Apps wenn sie laufen."""
        self.client.force_login(self.admin_user)
        response = self.client.get('/dashboard/')
        
        # Prüfe ob Links zu laufenden Apps angezeigt werden
        # (App 1 sollte running sein und einen Link haben)
        self.assertContains(response, 'Öffnen')
        self.assertContains(response, f'/App-{self.app1.id}')
