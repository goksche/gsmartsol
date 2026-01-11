"""
Unit Tests für WhitelistedEmail Model.
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.models import WhitelistedEmail

User = get_user_model()


class WhitelistedEmailTest(TestCase):
    """Tests für WhitelistedEmail Model."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123',
            is_staff=True
        )
    
    def test_whitelisted_email_creation(self):
        """Test: WhitelistedEmail kann erstellt werden."""
        whitelist = WhitelistedEmail.objects.create(
            email='test@example.com',
            created_by=self.admin_user
        )
        
        self.assertEqual(whitelist.email, 'test@example.com')
        self.assertTrue(whitelist.is_active)
        self.assertEqual(whitelist.created_by, self.admin_user)
        self.assertIsNotNone(whitelist.created_at)
    
    def test_whitelisted_email_str(self):
        """Test: WhitelistedEmail __str__ gibt E-Mail zurück."""
        whitelist = WhitelistedEmail.objects.create(
            email='test@example.com',
            created_by=self.admin_user
        )
        
        self.assertEqual(str(whitelist), 'test@example.com')
    
    def test_whitelisted_email_unique(self):
        """Test: E-Mail muss eindeutig sein."""
        WhitelistedEmail.objects.create(
            email='test@example.com',
            created_by=self.admin_user
        )
        
        with self.assertRaises(Exception):
            WhitelistedEmail.objects.create(
                email='test@example.com',
                created_by=self.admin_user
            )
    
    def test_is_email_whitelisted_active(self):
        """Test: is_email_whitelisted prüft aktive E-Mails."""
        WhitelistedEmail.objects.create(
            email='test@example.com',
            is_active=True,
            created_by=self.admin_user
        )
        
        self.assertTrue(WhitelistedEmail.is_email_whitelisted('test@example.com'))
        self.assertTrue(WhitelistedEmail.is_email_whitelisted('TEST@EXAMPLE.COM'))  # Case-insensitive
    
    def test_is_email_whitelisted_inactive(self):
        """Test: is_email_whitelisted ignoriert inaktive E-Mails."""
        WhitelistedEmail.objects.create(
            email='test@example.com',
            is_active=False,
            created_by=self.admin_user
        )
        
        self.assertFalse(WhitelistedEmail.is_email_whitelisted('test@example.com'))
    
    def test_is_email_whitelisted_not_exists(self):
        """Test: is_email_whitelisted gibt False zurück wenn E-Mail nicht existiert."""
        self.assertFalse(WhitelistedEmail.is_email_whitelisted('unknown@example.com'))
    
    def test_whitelisted_email_case_insensitive(self):
        """Test: Whitelist-Prüfung ist case-insensitive."""
        WhitelistedEmail.objects.create(
            email='Test@Example.com',
            created_by=self.admin_user
        )
        
        self.assertTrue(WhitelistedEmail.is_email_whitelisted('test@example.com'))
        self.assertTrue(WhitelistedEmail.is_email_whitelisted('TEST@EXAMPLE.COM'))
        self.assertTrue(WhitelistedEmail.is_email_whitelisted('TeSt@ExAmPlE.cOm'))
