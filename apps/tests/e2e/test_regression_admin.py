"""
Regression Tests: Admin-Interface weiterhin erreichbar nach Sprint 2.
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.core.cache import cache
from unittest.mock import patch
from apps.models import WhitelistedEmail, App
from apps.services.otp_service import OTPService

User = get_user_model()


class AdminRegressionTest(TestCase):
    """Regression Tests für Admin-Interface."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.client = Client()
        cache.clear()
        
        # Erstelle Admin-Benutzer
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        
        # Erstelle Whitelisted E-Mail
        WhitelistedEmail.objects.create(
            email='admin@example.com',
            is_active=True,
            created_by=self.admin_user
        )
        
        # Erstelle Test-App
        self.app = App.objects.create(
            name='Test App',
            description='Test Beschreibung',
            container_name='gsmartsol-app-1',
            port=8001,
            created_by=self.admin_user
        )
    
    def tearDown(self):
        """Räumt nach Tests auf."""
        cache.clear()
    
    def test_admin_interface_accessible_after_otp_login(self):
        """Test: Admin-Interface ist nach OTP-Login erreichbar."""
        email = 'admin@example.com'
        
        # OTP-Login durchführen
        with patch('apps.services.otp_service.OTPService.send_otp_email') as mock_send:
            mock_send.return_value = True
            
            self.client.post(reverse('login_request_otp'), {
                'email': email
            })
            
            cache_key = f"otp:{email}"
            otp_data = cache.get(cache_key)
            otp_code = otp_data['code']
            
            self.client.post(reverse('login_verify_otp'), {
                'otp': otp_code
            })
        
        # Teste verschiedene Admin-URLs
        urls = [
            reverse('admin:index'),
            '/admin/apps/',
            '/admin/apps/user/',
            '/admin/apps/app/',
            '/admin/apps/whitelistedemail/',
        ]
        
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f"URL {url} sollte erreichbar sein")
    
    def test_admin_user_list_accessible(self):
        """Test: User-Liste im Admin ist erreichbar."""
        # Login via OTP
        email = 'admin@example.com'
        
        with patch('apps.services.otp_service.OTPService.send_otp_email') as mock_send:
            mock_send.return_value = True
            
            self.client.post(reverse('login_request_otp'), {
                'email': email
            })
            
            cache_key = f"otp:{email}"
            otp_data = cache.get(cache_key)
            otp_code = otp_data['code']
            
            self.client.post(reverse('login_verify_otp'), {
                'otp': otp_code
            })
        
        response = self.client.get('/admin/apps/user/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'admin')
    
    def test_admin_app_list_accessible(self):
        """Test: App-Liste im Admin ist erreichbar."""
        # Login via OTP
        email = 'admin@example.com'
        
        with patch('apps.services.otp_service.OTPService.send_otp_email') as mock_send:
            mock_send.return_value = True
            
            self.client.post(reverse('login_request_otp'), {
                'email': email
            })
            
            cache_key = f"otp:{email}"
            otp_data = cache.get(cache_key)
            otp_code = otp_data['code']
            
            self.client.post(reverse('login_verify_otp'), {
                'otp': otp_code
            })
        
        response = self.client.get('/admin/apps/app/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test App')
    
    def test_admin_whitelist_accessible(self):
        """Test: Whitelist-Verwaltung im Admin ist erreichbar."""
        # Login via OTP
        email = 'admin@example.com'
        
        with patch('apps.services.otp_service.OTPService.send_otp_email') as mock_send:
            mock_send.return_value = True
            
            self.client.post(reverse('login_request_otp'), {
                'email': email
            })
            
            cache_key = f"otp:{email}"
            otp_data = cache.get(cache_key)
            otp_code = otp_data['code']
            
            self.client.post(reverse('login_verify_otp'), {
                'otp': otp_code
            })
        
        response = self.client.get('/admin/apps/whitelistedemail/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'admin@example.com')
    
    def test_admin_navigation_still_works(self):
        """Test: Navigation im Admin funktioniert weiterhin."""
        # Login via OTP
        email = 'admin@example.com'
        
        with patch('apps.services.otp_service.OTPService.send_otp_email') as mock_send:
            mock_send.return_value = True
            
            self.client.post(reverse('login_request_otp'), {
                'email': email
            })
            
            cache_key = f"otp:{email}"
            otp_data = cache.get(cache_key)
            otp_code = otp_data['code']
            
            self.client.post(reverse('login_verify_otp'), {
                'otp': otp_code
            })
        
        # Teste Navigation
        urls = [
            '/admin/',
            '/admin/apps/',
            '/admin/apps/user/',
            '/admin/apps/app/',
            '/admin/apps/whitelistedemail/',
        ]
        
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f"Navigation zu {url} sollte funktionieren")
    
    def test_homepage_still_accessible(self):
        """Test: Homepage ist weiterhin erreichbar."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'GSMartsol')
