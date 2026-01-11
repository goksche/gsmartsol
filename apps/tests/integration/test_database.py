"""
Integration Tests für Datenbankverbindung.
"""
from django.test import TestCase
from django.db import connection
from django.contrib.auth import get_user_model

User = get_user_model()


class DatabaseConnectionTest(TestCase):
    """Tests für Datenbankverbindung."""
    
    def test_database_connection(self):
        """Test: Datenbankverbindung funktioniert."""
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            self.assertEqual(result[0], 1)
    
    def test_database_user_creation(self):
        """Test: User kann in Datenbank gespeichert werden."""
        user = User.objects.create_user(
            username='dbtest',
            email='dbtest@example.com',
            password='testpass123'
        )
        self.assertIsNotNone(user.id)
        self.assertEqual(user.username, 'dbtest')
        
        # Prüfe ob User aus Datenbank geladen werden kann
        loaded_user = User.objects.get(id=user.id)
        self.assertEqual(loaded_user.username, 'dbtest')
    
    def test_database_transaction(self):
        """Test: Datenbank-Transaktionen funktionieren."""
        user_count_before = User.objects.count()
        
        User.objects.create_user(
            username='transactest',
            email='transactest@example.com',
            password='testpass123'
        )
        
        user_count_after = User.objects.count()
        self.assertEqual(user_count_after, user_count_before + 1)
