"""
E2E Tests für Homepage mit Sprint-Status.
"""
from django.test import TestCase, Client


class HomepageTest(TestCase):
    """E2E Tests für Homepage."""
    
    def setUp(self):
        """Setzt Test-Client vor."""
        self.client = Client()
    
    def test_homepage_accessible(self):
        """Test: Homepage ist erreichbar."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'GSMartsol Plattform')
        self.assertContains(response, 'Projektstatus')
    
    def test_homepage_shows_sprint_status(self):
        """Test: Homepage zeigt Sprint-Status."""
        response = self.client.get('/')
        self.assertContains(response, 'Sprint')
        self.assertContains(response, 'Features')
    
    def test_homepage_shows_current_sprint(self):
        """Test: Homepage zeigt aktuellen Sprint."""
        response = self.client.get('/')
        # Sollte Sprint 1 zeigen (aktuell completed)
        self.assertContains(response, 'Sprint 1')
        self.assertContains(response, 'Basis-Infrastruktur')
    
    def test_homepage_shows_all_sprints(self):
        """Test: Homepage zeigt alle 8 Sprints."""
        response = self.client.get('/')
        # Sollte alle 8 Sprints zeigen
        for i in range(1, 9):
            self.assertContains(response, f'Sprint {i}')
    
    def test_homepage_shows_progress(self):
        """Test: Homepage zeigt Fortschrittsanzeige."""
        response = self.client.get('/')
        self.assertContains(response, 'Gesamtfortschritt')
        self.assertContains(response, '%')
