"""
Unit Tests für Django Models.
"""
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from apps.models import App

User = get_user_model()


class UserModelTest(TestCase):
    """Tests für User Model."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_user_creation(self):
        """Test: User kann erstellt werden."""
        self.assertEqual(self.user.username, 'testuser')
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertTrue(self.user.check_password('testpass123'))
    
    def test_user_str(self):
        """Test: User __str__ gibt Username zurück."""
        self.assertEqual(str(self.user), 'testuser')
    
    def test_user_email_unique(self):
        """Test: E-Mail muss eindeutig sein."""
        with self.assertRaises(Exception):
            User.objects.create_user(
                username='testuser2',
                email='test@example.com',
                password='testpass123'
            )
    
    def test_user_created_at(self):
        """Test: created_at wird automatisch gesetzt."""
        self.assertIsNotNone(self.user.created_at)


class AppModelTest(TestCase):
    """Tests für App Model."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.app = App.objects.create(
            name='Test App',
            description='Test Beschreibung',
            container_name='gsmartsol-app-1',
            port=8001,
            created_by=self.user
        )
    
    def test_app_creation(self):
        """Test: App kann erstellt werden."""
        self.assertEqual(self.app.name, 'Test App')
        self.assertEqual(self.app.container_name, 'gsmartsol-app-1')
        self.assertEqual(self.app.port, 8001)
        self.assertEqual(self.app.status, 'stopped')
    
    def test_app_str(self):
        """Test: App __str__ gibt Name und Container zurück."""
        expected = f"{self.app.name} ({self.app.container_name})"
        self.assertEqual(str(self.app), expected)
    
    def test_app_port_unique(self):
        """Test: Port muss eindeutig sein."""
        with self.assertRaises(Exception):
            App.objects.create(
                name='Test App 2',
                container_name='gsmartsol-app-2',
                port=8001,  # Gleicher Port
                created_by=self.user
            )
    
    def test_app_port_validation(self):
        """Test: Port muss zwischen 8000 und 65535 sein."""
        # Port zu klein
        app = App(
            name='Test App',
            container_name='gsmartsol-app-3',
            port=7999,
            created_by=self.user
        )
        with self.assertRaises(ValidationError):
            app.full_clean()
        
        # Port zu groß
        app.port = 65536
        with self.assertRaises(ValidationError):
            app.full_clean()
    
    def test_app_get_full_image_name(self):
        """Test: get_full_image_name gibt vollständigen Image-Namen zurück."""
        self.app.image_name = 'test-image'
        self.app.image_tag = 'v1.0'
        self.assertEqual(self.app.get_full_image_name(), 'test-image:v1.0')
        
        # Ohne Image-Name
        self.app.image_name = ''
        self.assertIsNone(self.app.get_full_image_name())
    
    def test_app_created_at(self):
        """Test: created_at wird automatisch gesetzt."""
        self.assertIsNotNone(self.app.created_at)
    
    def test_app_status_choices(self):
        """Test: Status muss gültige Wahl sein."""
        valid_statuses = ['stopped', 'running', 'error', 'starting', 'stopping']
        for status in valid_statuses:
            self.app.status = status
            self.app.save()
            self.assertEqual(self.app.status, status)
