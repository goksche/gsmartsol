"""
Unit Tests für Django Settings.
"""
from django.test import TestCase, override_settings
from django.conf import settings
import os


class SettingsTest(TestCase):
    """Tests für Django Settings-Konfiguration."""
    
    def test_database_config(self):
        """Test: Datenbank-Konfiguration ist vorhanden."""
        self.assertIn('default', settings.DATABASES)
        self.assertEqual(settings.DATABASES['default']['ENGINE'], 'django.db.backends.postgresql')
        self.assertIn('NAME', settings.DATABASES['default'])
        self.assertIn('USER', settings.DATABASES['default'])
        self.assertIn('HOST', settings.DATABASES['default'])
    
    def test_static_files_config(self):
        """Test: Static Files-Konfiguration ist vorhanden."""
        self.assertIsNotNone(settings.STATIC_URL)
        self.assertIsNotNone(settings.STATIC_ROOT)
        self.assertIsInstance(settings.STATICFILES_DIRS, list)
    
    def test_media_files_config(self):
        """Test: Media Files-Konfiguration ist vorhanden."""
        self.assertIsNotNone(settings.MEDIA_URL)
        self.assertIsNotNone(settings.MEDIA_ROOT)
    
    def test_installed_apps(self):
        """Test: Notwendige Apps sind installiert."""
        self.assertIn('django.contrib.admin', settings.INSTALLED_APPS)
        self.assertIn('django.contrib.auth', settings.INSTALLED_APPS)
        self.assertIn('apps', settings.INSTALLED_APPS)
    
    def test_custom_user_model(self):
        """Test: Custom User Model ist konfiguriert."""
        self.assertEqual(settings.AUTH_USER_MODEL, 'apps.User')
    
    def test_docker_socket_path(self):
        """Test: Docker Socket Path ist konfiguriert."""
        self.assertIsNotNone(settings.DOCKER_SOCKET_PATH)
    
    def test_ssh_config(self):
        """Test: SSH-Konfiguration ist vorhanden."""
        self.assertIsNotNone(settings.SSH_HOST)
        self.assertIsNotNone(settings.SSH_USER)
        self.assertIsInstance(settings.SSH_PORT, int)
    
    def test_allowed_hosts(self):
        """Test: ALLOWED_HOSTS ist konfiguriert."""
        self.assertIsInstance(settings.ALLOWED_HOSTS, list)
        self.assertGreater(len(settings.ALLOWED_HOSTS), 0)
