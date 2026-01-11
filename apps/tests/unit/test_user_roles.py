"""
Unit Tests für User-Rollen und Permissions.
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission

User = get_user_model()


class UserRolesTest(TestCase):
    """Tests für User-Rollen-System."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123',
            is_staff=True,
            is_superuser=True
        )
        
        self.regular_user = User.objects.create_user(
            username='user',
            email='user@example.com',
            password='userpass123',
            is_staff=False,
            is_superuser=False
        )
    
    def test_user_role_admin(self):
        """Test: Admin-Benutzer hat Admin-Rolle."""
        self.assertEqual(self.admin_user.role, User.ROLE_ADMIN)
        self.assertTrue(self.admin_user.is_admin())
        self.assertFalse(self.admin_user.is_regular_user())
    
    def test_user_role_regular(self):
        """Test: Normaler Benutzer hat User-Rolle."""
        self.assertEqual(self.regular_user.role, User.ROLE_USER)
        self.assertFalse(self.regular_user.is_admin())
        self.assertTrue(self.regular_user.is_regular_user())
    
    def test_user_role_staff(self):
        """Test: Staff-Benutzer hat Admin-Rolle."""
        staff_user = User.objects.create_user(
            username='staff',
            email='staff@example.com',
            password='staffpass123',
            is_staff=True,
            is_superuser=False
        )
        
        self.assertEqual(staff_user.role, User.ROLE_ADMIN)
        self.assertTrue(staff_user.is_admin())
    
    def test_user_has_app_permission_superuser(self):
        """Test: Superuser hat alle Permissions."""
        self.assertTrue(self.admin_user.has_app_permission('can_manage_apps'))
        self.assertTrue(self.admin_user.has_app_permission('can_view_apps'))
        self.assertTrue(self.admin_user.has_app_permission('can_manage_users'))
        self.assertTrue(self.admin_user.has_app_permission('can_manage_whitelist'))
    
    def test_user_has_app_permission_with_permission(self):
        """Test: Benutzer mit Permission hat Zugriff."""
        # Füge Permission hinzu
        permission = Permission.objects.get(codename='can_manage_apps')
        self.regular_user.user_permissions.add(permission)
        
        self.assertTrue(self.regular_user.has_app_permission('can_manage_apps'))
        self.assertFalse(self.regular_user.has_app_permission('can_manage_users'))
    
    def test_user_has_app_permission_without_permission(self):
        """Test: Benutzer ohne Permission hat keinen Zugriff."""
        self.assertFalse(self.regular_user.has_app_permission('can_manage_apps'))
        self.assertFalse(self.regular_user.has_app_permission('can_view_apps'))
    
    def test_user_meta_permissions(self):
        """Test: Custom Permissions sind definiert."""
        # Prüfe ob Permissions existieren
        permissions = Permission.objects.filter(content_type__app_label='apps')
        permission_codenames = [p.codename for p in permissions]
        
        expected_permissions = [
            'can_manage_apps',
            'can_view_apps',
            'can_manage_users',
            'can_manage_whitelist',
        ]
        
        for perm in expected_permissions:
            self.assertIn(perm, permission_codenames, f"Permission {perm} sollte existieren")
