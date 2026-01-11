"""
Regression Tests: Dashboard und Container-Management funktionieren weiterhin nach Sprint 6.
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.core.cache import cache
from unittest.mock import patch
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from apps.models import WhitelistedEmail, App
from apps.services.otp_service import OTPService

User = get_user_model()


class FeedbackRegressionTest(TestCase):
    """Regression Tests für Dashboard und Container-Management nach Sprint 6."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.client = Client()
        self.api_client = APIClient()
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
    
    def test_dashboard_still_accessible(self):
        """Test: Dashboard ist weiterhin erreichbar."""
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
        
        # Dashboard sollte erreichbar sein
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard')
    
    def test_homepage_still_accessible(self):
        """Test: Homepage ist weiterhin erreichbar."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'GSMartsol')
    
    def test_admin_interface_still_works(self):
        """Test: Admin-Interface funktioniert weiterhin."""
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
        
        # Admin sollte erreichbar sein
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
    
    def test_api_feedback_does_not_break_dashboard(self):
        """Test: Feedback-API bricht Dashboard nicht."""
        # Erstelle Feedback über API
        refresh = RefreshToken.for_user(self.admin_user)
        access_token = str(refresh.access_token)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        url = reverse('feedback-list')
        data = {
            'app': self.app.id,
            'comment': 'Test Feedback',
            'rating': 5
        }
        
        response = self.api_client.post(url, data, format='json')
        self.assertEqual(response.status_code, 201)
        
        # Dashboard sollte weiterhin funktionieren
        # Login via OTP für Dashboard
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
        
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
    
    def test_container_management_still_works(self):
        """Test: Container-Management funktioniert weiterhin (wenn vorhanden)."""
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
        
        # Admin-Interface für Apps sollte erreichbar sein
        response = self.client.get('/admin/apps/app/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test App')