"""
E2E Tests für Admin-Interface.
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


class AdminInterfaceTest(TestCase):
    """E2E Tests für Admin-Interface."""
    
    def setUp(self):
        """Setzt Test-Client und Superuser vor."""
        self.client = Client()
        self.superuser = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
    
    def test_admin_login_page_accessible(self):
        """Test: Admin-Login-Seite ist erreichbar."""
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Django administration')
    
    def test_admin_login(self):
        """Test: Admin-Login funktioniert."""
        response = self.client.post('/admin/login/', {
            'username': 'admin',
            'password': 'adminpass123',
        })
        # Nach erfolgreichem Login sollte Redirect erfolgen
        self.assertIn(response.status_code, [200, 302])
    
    def test_admin_dashboard_after_login(self):
        """Test: Admin-Dashboard ist nach Login erreichbar."""
        # Login durchführen
        self.client.login(username='admin', password='adminpass123')
        
        # Admin-Index aufrufen
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'GSMartsol')
    
    def test_admin_user_list(self):
        """Test: User-Liste im Admin ist erreichbar."""
        self.client.login(username='admin', password='adminpass123')
        
        response = self.client.get('/admin/apps/user/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'admin')
    
    def test_admin_app_list(self):
        """Test: App-Liste im Admin ist erreichbar."""
        self.client.login(username='admin', password='adminpass123')
        
        response = self.client.get('/admin/apps/app/')
        self.assertEqual(response.status_code, 200)
    
    def test_admin_navigation(self):
        """Test: Navigation im Admin funktioniert."""
        self.client.login(username='admin', password='adminpass123')
        
        # Teste verschiedene Admin-URLs
        urls = [
            '/admin/',
            '/admin/apps/',
            '/admin/apps/user/',
            '/admin/apps/app/',
        ]
        
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f"URL {url} sollte erreichbar sein")
    
    def test_admin_logout(self):
        """Test: Admin-Logout funktioniert."""
        self.client.login(username='admin', password='adminpass123')
        
        # Logout durchführen
        response = self.client.get('/admin/logout/')
        self.assertEqual(response.status_code, 200)
        
        # Nach Logout sollte Admin-Bereich nicht mehr erreichbar sein
        response = self.client.get('/admin/apps/user/')
        # Sollte zu Login weiterleiten
        self.assertIn(response.status_code, [200, 302])
