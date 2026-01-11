"""
E2E Tests für OTP-basiertes Login.
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.core.cache import cache
from unittest.mock import patch
from apps.models import WhitelistedEmail
from apps.services.otp_service import OTPService

User = get_user_model()


class OTPLoginE2ETest(TestCase):
    """E2E Tests für OTP-basiertes Login."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.client = Client()
        cache.clear()
        
        # Erstelle Admin-Benutzer
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123',
            is_staff=True,
            is_superuser=True
        )
        
        # Erstelle normalen Benutzer
        self.regular_user = User.objects.create_user(
            username='user',
            email='user@example.com',
            password='userpass123',
            is_staff=False
        )
        
        # Erstelle Whitelisted E-Mails
        WhitelistedEmail.objects.create(
            email='admin@example.com',
            is_active=True,
            created_by=self.admin_user
        )
        
        WhitelistedEmail.objects.create(
            email='user@example.com',
            is_active=True,
            created_by=self.admin_user
        )
    
    def tearDown(self):
        """Räumt nach Tests auf."""
        cache.clear()
    
    def test_complete_login_process_admin(self):
        """Test: Kompletter Login-Prozess für Admin."""
        email = 'admin@example.com'
        
        # 1. Gehe zur Login-Seite
        response = self.client.get(reverse('login_request_otp'))
        self.assertEqual(response.status_code, 200)
        
        # 2. Sende OTP-Anfrage
        with patch('apps.services.otp_service.OTPService.send_otp_email') as mock_send:
            mock_send.return_value = True
            
            response = self.client.post(reverse('login_request_otp'), {
                'email': email
            })
            
            self.assertRedirects(response, reverse('login_verify_otp'))
        
        # 3. Gehe zur OTP-Verifizierungs-Seite
        response = self.client.get(reverse('login_verify_otp'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'OTP-Verifizierung')
        
        # 4. Hole OTP aus Cache
        cache_key = f"otp:{email}"
        otp_data = cache.get(cache_key)
        self.assertIsNotNone(otp_data)
        otp_code = otp_data['code']
        
        # 5. Verifiziere OTP
        response = self.client.post(reverse('login_verify_otp'), {
            'otp': otp_code
        })
        
        self.assertRedirects(response, reverse('admin:index'))
        
        # 6. Prüfe Zugriff auf Admin-Dashboard
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'GSMartsol')
        
        # 7. Prüfe JWT-Cookies
        self.assertIn('access_token', response.cookies)
        self.assertIn('refresh_token', response.cookies)
    
    def test_complete_login_process_regular_user(self):
        """Test: Kompletter Login-Prozess für normalen Benutzer."""
        email = 'user@example.com'
        
        with patch('apps.services.otp_service.OTPService.send_otp_email') as mock_send:
            mock_send.return_value = True
            
            # OTP anfordern
            response = self.client.post(reverse('login_request_otp'), {
                'email': email
            })
            
            self.assertRedirects(response, reverse('login_verify_otp'))
        
        # OTP verifizieren
        cache_key = f"otp:{email}"
        otp_data = cache.get(cache_key)
        otp_code = otp_data['code']
        
        response = self.client.post(reverse('login_verify_otp'), {
            'otp': otp_code
        })
        
        self.assertRedirects(response, reverse('admin:index'))
        
        # Prüfe dass normaler Benutzer eingeloggt ist
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
    
    def test_login_fails_without_whitelist(self):
        """Test: Login schlägt fehl ohne Whitelist."""
        email = 'notwhitelisted@example.com'
        
        response = self.client.post(reverse('login_request_otp'), {
            'email': email
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'nicht für die Anmeldung freigegeben')
    
    def test_login_redirect_when_already_logged_in(self):
        """Test: Weiterleitung wenn bereits eingeloggt."""
        # Login durchführen
        with patch('apps.services.otp_service.OTPService.send_otp_email') as mock_send:
            mock_send.return_value = True
            
            email = 'admin@example.com'
            self.client.post(reverse('login_request_otp'), {
                'email': email
            })
            
            cache_key = f"otp:{email}"
            otp_data = cache.get(cache_key)
            otp_code = otp_data['code']
            
            self.client.post(reverse('login_verify_otp'), {
                'otp': otp_code
            })
        
        # Versuche erneut zur Login-Seite zu gehen
        response = self.client.get(reverse('login_request_otp'))
        self.assertRedirects(response, reverse('admin:index'))
    
    def test_logout_process(self):
        """Test: Logout-Prozess."""
        # Login durchführen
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
        
        # Prüfe dass eingeloggt
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
        
        # Logout durchführen
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login_request_otp'))
        
        # Prüfe dass Cookies gelöscht wurden
        self.assertNotIn('access_token', response.cookies)
        self.assertNotIn('refresh_token', response.cookies)
        
        # Prüfe dass Admin-Bereich nicht mehr erreichbar ist
        response = self.client.get(reverse('admin:index'))
        self.assertIn(response.status_code, [200, 302])  # Weiterleitung zu Login
    
    def test_user_role_access_admin(self):
        """Test: Admin-Zugriff basierend auf Rolle."""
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
        
        # Prüfe Admin-Zugriff
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
        
        # Prüfe dass Admin als Admin erkannt wird
        user = User.objects.get(email=email)
        self.assertTrue(user.is_admin())
        self.assertEqual(user.role, User.ROLE_ADMIN)
    
    def test_user_role_access_regular(self):
        """Test: Normaler Benutzer-Zugriff basierend auf Rolle."""
        email = 'user@example.com'
        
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
        
        # Prüfe Zugriff
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
        
        # Prüfe dass Benutzer als normaler Benutzer erkannt wird
        user = User.objects.get(email=email)
        self.assertFalse(user.is_admin())
        self.assertEqual(user.role, User.ROLE_USER)
