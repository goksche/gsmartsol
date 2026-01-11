"""
Integration Tests für Login-Flow.
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.core.cache import cache
from unittest.mock import patch
from apps.models import WhitelistedEmail
from apps.services.otp_service import OTPService

User = get_user_model()


class LoginFlowTest(TestCase):
    """Integration Tests für Login-Flow."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.client = Client()
        cache.clear()
        
        # Erstelle Admin-Benutzer
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123',
            is_staff=True
        )
        
        # Erstelle Whitelisted E-Mail
        WhitelistedEmail.objects.create(
            email='admin@example.com',
            is_active=True,
            created_by=self.admin_user
        )
    
    def tearDown(self):
        """Räumt nach Tests auf."""
        cache.clear()
    
    def test_login_request_page_accessible(self):
        """Test: Login-Seite ist erreichbar."""
        response = self.client.get(reverse('login_request_otp'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Anmeldung')
        self.assertContains(response, 'E-Mail-Adresse')
    
    def test_login_request_otp_with_whitelisted_email(self):
        """Test: OTP-Anfrage mit whitelisted E-Mail."""
        email = 'admin@example.com'
        
        with patch('apps.services.otp_service.OTPService.send_otp_email') as mock_send:
            mock_send.return_value = True
            
            response = self.client.post(reverse('login_request_otp'), {
                'email': email
            })
            
            # Sollte zu OTP-Verifizierung weiterleiten
            self.assertRedirects(response, reverse('login_verify_otp'))
            
            # Prüfe Session-Daten
            self.assertEqual(self.client.session.get('otp_email'), email)
            self.assertTrue(self.client.session.get('otp_requested'))
    
    def test_login_request_otp_with_non_whitelisted_email(self):
        """Test: OTP-Anfrage mit nicht-whitelisted E-Mail."""
        email = 'notwhitelisted@example.com'
        
        response = self.client.post(reverse('login_request_otp'), {
            'email': email
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'nicht für die Anmeldung freigegeben')
        
        # Prüfe dass keine Session-Daten gesetzt wurden
        self.assertIsNone(self.client.session.get('otp_email'))
    
    def test_login_verify_otp_success(self):
        """Test: OTP-Verifizierung erfolgreich."""
        email = 'admin@example.com'
        otp_code = '123456'
        
        # Setze Session-Daten
        session = self.client.session
        session['otp_email'] = email
        session['otp_requested'] = True
        session.save()
        
        # Speichere OTP
        OTPService.store_otp(email, otp_code)
        
        response = self.client.post(reverse('login_verify_otp'), {
            'otp': otp_code
        })
        
        # Sollte zum Admin weiterleiten
        self.assertRedirects(response, reverse('admin:index'))
        
        # Prüfe dass Benutzer eingeloggt ist
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        
        # Prüfe dass JWT-Cookies gesetzt wurden
        self.assertIn('access_token', response.cookies)
        self.assertIn('refresh_token', response.cookies)
    
    def test_login_verify_otp_invalid_code(self):
        """Test: OTP-Verifizierung mit ungültigem Code."""
        email = 'admin@example.com'
        otp_code = '123456'
        wrong_code = '654321'
        
        # Setze Session-Daten
        session = self.client.session
        session['otp_email'] = email
        session['otp_requested'] = True
        session.save()
        
        # Speichere OTP
        OTPService.store_otp(email, otp_code)
        
        response = self.client.post(reverse('login_verify_otp'), {
            'otp': wrong_code
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ungültig', count=None)
        
        # Prüfe dass Benutzer nicht eingeloggt ist
        self.assertFalse(hasattr(response.wsgi_request, 'user') or 
                        not response.wsgi_request.user.is_authenticated)
    
    def test_login_verify_otp_without_request(self):
        """Test: OTP-Verifizierung ohne vorherige Anfrage."""
        response = self.client.get(reverse('login_verify_otp'))
        
        # Sollte zur Login-Seite weiterleiten
        self.assertRedirects(response, reverse('login_request_otp'))
    
    def test_complete_login_flow(self):
        """Test: Kompletter Login-Flow."""
        email = 'admin@example.com'
        
        # 1. OTP anfordern
        with patch('apps.services.otp_service.OTPService.send_otp_email') as mock_send:
            mock_send.return_value = True
            
            response = self.client.post(reverse('login_request_otp'), {
                'email': email
            })
            
            self.assertRedirects(response, reverse('login_verify_otp'))
        
        # 2. Hole OTP aus Cache (in echt würde er per E-Mail kommen)
        cache_key = f"otp:{email}"
        otp_data = cache.get(cache_key)
        self.assertIsNotNone(otp_data)
        otp_code = otp_data['code']
        
        # 3. OTP verifizieren
        response = self.client.post(reverse('login_verify_otp'), {
            'otp': otp_code
        })
        
        self.assertRedirects(response, reverse('admin:index'))
        
        # 4. Prüfe dass Zugriff auf Admin-Bereich möglich ist
        response = self.client.get(reverse('admin:index'))
        self.assertEqual(response.status_code, 200)
    
    def test_session_management_after_login(self):
        """Test: Session-Management nach Login."""
        email = 'admin@example.com'
        otp_code = '123456'
        
        # Setze Session-Daten
        session = self.client.session
        session['otp_email'] = email
        session['otp_requested'] = True
        session.save()
        
        # Speichere OTP
        OTPService.store_otp(email, otp_code)
        
        # Login durchführen
        response = self.client.post(reverse('login_verify_otp'), {
            'otp': otp_code
        })
        
        # Prüfe dass Session-Daten gelöscht wurden
        self.assertIsNone(self.client.session.get('otp_email'))
        self.assertIsNone(self.client.session.get('otp_requested'))
        
        # Prüfe dass Benutzer-Session aktiv ist
        self.assertTrue(self.client.session.get('_auth_user_id') is not None)
