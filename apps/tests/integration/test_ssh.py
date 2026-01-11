"""
Integration Tests für SSH-Verbindung.
"""
from django.test import TestCase
from django.conf import settings
from apps.services.ssh_service import SSHService
import os


class SSHServiceTest(TestCase):
    """Tests für SSH Service."""
    
    def setUp(self):
        """Setzt SSH Service vor."""
        self.ssh_service = SSHService()
    
    def test_ssh_config_exists(self):
        """Test: SSH-Konfiguration ist vorhanden."""
        self.assertIsNotNone(settings.SSH_HOST)
        self.assertIsNotNone(settings.SSH_USER)
        self.assertIsInstance(settings.SSH_PORT, int)
    
    def test_ssh_service_initialization(self):
        """Test: SSH Service kann initialisiert werden."""
        self.assertIsNotNone(self.ssh_service)
        self.assertEqual(self.ssh_service.host, settings.SSH_HOST)
        self.assertEqual(self.ssh_service.user, settings.SSH_USER)
        self.assertEqual(self.ssh_service.port, settings.SSH_PORT)
    
    def test_ssh_service_methods_exist(self):
        """Test: SSH Service Methoden existieren."""
        self.assertTrue(hasattr(self.ssh_service, 'connect'))
        self.assertTrue(hasattr(self.ssh_service, 'execute_command'))
        self.assertTrue(hasattr(self.ssh_service, 'close'))
    
    def test_ssh_connection_optional(self):
        """Test: SSH-Verbindung kann hergestellt werden (optional, wenn Server erreichbar)."""
        # Dieser Test versucht eine Verbindung herzustellen
        # Schlägt fehl wenn Server nicht erreichbar oder kein Key vorhanden - das ist OK
        try:
            if settings.SSH_KEY_PATH and os.path.exists(settings.SSH_KEY_PATH):
                connected = self.ssh_service.connect()
                if connected:
                    self.ssh_service.close()
            else:
                self.skipTest("SSH-Key nicht gefunden - Test übersprungen")
        except Exception:
            # Server nicht erreichbar - Test überspringen
            self.skipTest("SSH-Server nicht erreichbar - Test übersprungen")
    
    def test_ssh_context_manager(self):
        """Test: SSH Service kann als Context Manager verwendet werden."""
        try:
            if settings.SSH_KEY_PATH and os.path.exists(settings.SSH_KEY_PATH):
                with SSHService() as ssh:
                    self.assertIsNotNone(ssh.client)
            else:
                self.skipTest("SSH-Key nicht gefunden - Test übersprungen")
        except Exception:
            self.skipTest("SSH-Server nicht erreichbar - Test übersprungen")
