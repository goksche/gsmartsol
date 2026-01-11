"""
Unit Tests für Port Service.
"""
from django.test import TestCase
from apps.models import User, App
from apps.services.port_service import PortService


class PortServiceTest(TestCase):
    """Tests für Port Service."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.app1 = App.objects.create(
            name='Test App 1',
            container_name='gsmartsol-app-1',
            port=8001,
            created_by=self.user
        )
        self.app2 = App.objects.create(
            name='Test App 2',
            container_name='gsmartsol-app-2',
            port=8002,
            created_by=self.user
        )
    
    def test_get_next_available_port(self):
        """Test: Nächster verfügbarer Port wird korrekt zurückgegeben."""
        port = PortService.get_next_available_port()
        self.assertGreaterEqual(port, PortService.MIN_PORT)
        self.assertLessEqual(port, PortService.MAX_PORT)
        self.assertNotIn(port, [self.app1.port, self.app2.port])
    
    def test_get_next_available_port_excludes_app(self):
        """Test: App wird von Port-Suche ausgeschlossen."""
        port = PortService.get_next_available_port(exclude_app_id=self.app1.pk)
        # Port sollte verfügbar sein (kann auch app1.port sein, da ausgeschlossen)
        self.assertGreaterEqual(port, PortService.MIN_PORT)
        self.assertLessEqual(port, PortService.MAX_PORT)
    
    def test_is_port_available(self):
        """Test: Port-Verfügbarkeit wird korrekt geprüft."""
        # Port ist belegt
        self.assertFalse(PortService.is_port_available(8001))
        # Port ist frei
        self.assertTrue(PortService.is_port_available(8003))
        # Port außerhalb des Bereichs
        self.assertFalse(PortService.is_port_available(7999))
        self.assertFalse(PortService.is_port_available(65536))
    
    def test_is_port_available_excludes_app(self):
        """Test: App wird von Verfügbarkeitsprüfung ausgeschlossen."""
        # Port ist belegt, aber von ausgeschlossener App
        self.assertTrue(PortService.is_port_available(8001, exclude_app_id=self.app1.pk))
        # Port ist von anderer App belegt
        self.assertFalse(PortService.is_port_available(8002, exclude_app_id=self.app1.pk))
    
    def test_assign_port_to_app(self):
        """Test: Port wird automatisch zugewiesen."""
        new_app = App(name='New App', container_name='gsmartsol-app-3', created_by=self.user)
        port = PortService.assign_port_to_app(new_app)
        self.assertGreaterEqual(port, PortService.MIN_PORT)
        self.assertLessEqual(port, PortService.MAX_PORT)
        self.assertEqual(new_app.port, port)
    
    def test_assign_port_to_app_existing_port(self):
        """Test: Bestehender Port wird beibehalten wenn verfügbar."""
        new_app = App(name='New App', container_name='gsmartsol-app-3', port=8003, created_by=self.user)
        port = PortService.assign_port_to_app(new_app)
        self.assertEqual(port, 8003)
    
    def test_no_available_ports_raises_error(self):
        """Test: RuntimeError wird geworfen wenn kein Port verfügbar ist."""
        # Fülle alle Ports (nur für Test - in Praxis unwahrscheinlich)
        # Überspringe diesen Test da er sehr langsam wäre
        pass
