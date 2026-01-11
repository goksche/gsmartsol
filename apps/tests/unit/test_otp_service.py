"""
Unit Tests für OTP-Service.
"""
from django.test import TestCase
from django.core.cache import cache
from django.core import mail
from unittest.mock import patch, MagicMock
from apps.services.otp_service import OTPService


class OTPServiceTest(TestCase):
    """Tests für OTP-Service."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        cache.clear()
    
    def tearDown(self):
        """Räumt nach Tests auf."""
        cache.clear()
    
    def test_generate_otp(self):
        """Test: OTP-Generierung erstellt 6-stellige numerische Codes."""
        otp1 = OTPService.generate_otp()
        otp2 = OTPService.generate_otp()
        
        # Prüfe Länge
        self.assertEqual(len(otp1), 6)
        self.assertEqual(len(otp2), 6)
        
        # Prüfe dass nur Ziffern enthalten sind
        self.assertTrue(otp1.isdigit())
        self.assertTrue(otp2.isdigit())
        
        # Prüfe dass OTPs unterschiedlich sind (sehr wahrscheinlich)
        self.assertNotEqual(otp1, otp2)
    
    def test_store_otp(self):
        """Test: OTP wird im Cache gespeichert."""
        email = 'test@example.com'
        otp_code = '123456'
        
        OTPService.store_otp(email, otp_code)
        
        cache_key = f"otp:{email}"
        stored_data = cache.get(cache_key)
        
        self.assertIsNotNone(stored_data)
        self.assertEqual(stored_data['code'], otp_code)
        self.assertEqual(stored_data['attempts'], 0)
        self.assertIn('created_at', stored_data)
    
    @patch('apps.services.otp_service.send_mail')
    def test_send_otp_email(self, mock_send_mail):
        """Test: OTP wird per E-Mail versendet."""
        email = 'test@example.com'
        otp_code = '123456'
        
        mock_send_mail.return_value = True
        
        result = OTPService.send_otp_email(email, otp_code)
        
        self.assertTrue(result)
        mock_send_mail.assert_called_once()
        
        # Prüfe E-Mail-Inhalt
        call_args = mock_send_mail.call_args
        self.assertIn(otp_code, call_args[1]['message'])
        self.assertEqual(call_args[1]['recipient_list'][0], email)
    
    @patch('apps.services.otp_service.send_mail')
    def test_send_otp_email_failure(self, mock_send_mail):
        """Test: E-Mail-Versand-Fehler wird behandelt."""
        email = 'test@example.com'
        otp_code = '123456'
        
        mock_send_mail.side_effect = Exception("SMTP Error")
        
        result = OTPService.send_otp_email(email, otp_code)
        
        self.assertFalse(result)
    
    def test_verify_otp_success(self):
        """Test: OTP-Verifizierung bei gültigem Code."""
        email = 'test@example.com'
        otp_code = '123456'
        
        OTPService.store_otp(email, otp_code)
        
        success, message = OTPService.verify_otp(email, otp_code)
        
        self.assertTrue(success)
        self.assertIn("erfolgreich", message.lower())
        
        # Prüfe dass OTP nach Verifizierung gelöscht wurde
        cache_key = f"otp:{email}"
        self.assertIsNone(cache.get(cache_key))
    
    def test_verify_otp_invalid_code(self):
        """Test: OTP-Verifizierung bei ungültigem Code."""
        email = 'test@example.com'
        otp_code = '123456'
        wrong_code = '654321'
        
        OTPService.store_otp(email, otp_code)
        
        success, message = OTPService.verify_otp(email, wrong_code)
        
        self.assertFalse(success)
        self.assertIn("ungültig", message.lower() or "invalid")
        
        # Prüfe dass OTP noch vorhanden ist (für weitere Versuche)
        cache_key = f"otp:{email}"
        stored_data = cache.get(cache_key)
        self.assertIsNotNone(stored_data)
        self.assertEqual(stored_data['attempts'], 1)
    
    def test_verify_otp_expired(self):
        """Test: OTP-Verifizierung bei abgelaufenem Code."""
        email = 'test@example.com'
        otp_code = '123456'
        
        # OTP nicht speichern (simuliert Ablauf)
        success, message = OTPService.verify_otp(email, otp_code)
        
        self.assertFalse(success)
        self.assertIn("abgelaufen", message.lower() or "expired")
    
    def test_verify_otp_max_attempts(self):
        """Test: OTP-Verifizierung bei maximalen Versuchen."""
        email = 'test@example.com'
        otp_code = '123456'
        wrong_code = '654321'
        
        OTPService.store_otp(email, otp_code)
        
        # Führe maximale Anzahl Versuche aus
        for _ in range(OTPService.OTP_MAX_ATTEMPTS):
            success, _ = OTPService.verify_otp(email, wrong_code)
            self.assertFalse(success)
        
        # Nächster Versuch sollte fehlschlagen
        success, message = OTPService.verify_otp(email, otp_code)
        self.assertFalse(success)
        self.assertIn("zu viele", message.lower() or "too many")
    
    @patch('apps.services.otp_service.OTPService.send_otp_email')
    def test_generate_and_send_otp(self, mock_send):
        """Test: Generiere und sende OTP."""
        email = 'test@example.com'
        mock_send.return_value = True
        
        success, otp_code, message = OTPService.generate_and_send_otp(email)
        
        self.assertTrue(success)
        self.assertIsNone(otp_code)  # OTP sollte nicht zurückgegeben werden
        self.assertIn(email, message)
        
        # Prüfe dass OTP im Cache gespeichert wurde
        cache_key = f"otp:{email}"
        stored_data = cache.get(cache_key)
        self.assertIsNotNone(stored_data)
    
    def test_delete_otp(self):
        """Test: OTP wird gelöscht."""
        email = 'test@example.com'
        otp_code = '123456'
        
        OTPService.store_otp(email, otp_code)
        OTPService.delete_otp(email)
        
        cache_key = f"otp:{email}"
        self.assertIsNone(cache.get(cache_key))
