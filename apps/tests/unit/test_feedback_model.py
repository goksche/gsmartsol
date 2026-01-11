"""
Unit Tests für Feedback-Model.
"""
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from apps.models import Feedback, App

User = get_user_model()


class FeedbackModelTest(TestCase):
    """Tests für Feedback Model."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        self.app = App.objects.create(
            name='Test App',
            container_name='test-app-1',
            port=8000,
            created_by=self.user
        )
    
    def test_feedback_creation(self):
        """Test: Feedback kann erstellt werden."""
        feedback = Feedback.objects.create(
            app=self.app,
            user=self.user,
            category=Feedback.CATEGORY_RATING,
            comment='Sehr gute App!',
            rating=5
        )
        
        self.assertEqual(feedback.app, self.app)
        self.assertEqual(feedback.user, self.user)
        self.assertEqual(feedback.category, Feedback.CATEGORY_RATING)
        self.assertEqual(feedback.comment, 'Sehr gute App!')
        self.assertEqual(feedback.rating, 5)
        self.assertIsNotNone(feedback.created_at)
    
    def test_feedback_without_rating(self):
        """Test: Feedback kann ohne Rating erstellt werden."""
        feedback = Feedback.objects.create(
            app=self.app,
            user=self.user,
            category=Feedback.CATEGORY_BUG,
            comment='Bug gefunden!'
        )
        
        self.assertIsNone(feedback.rating)
        self.assertEqual(feedback.category, Feedback.CATEGORY_BUG)
    
    def test_feedback_str(self):
        """Test: Feedback __str__ gibt korrekten String zurück."""
        feedback = Feedback.objects.create(
            app=self.app,
            user=self.user,
            category=Feedback.CATEGORY_IMPROVEMENT,
            comment='Verbesserungsvorschlag'
        )
        
        expected_str = f"Feedback für {self.app.name} von {self.user.email} ({Feedback.CATEGORY_IMPROVEMENT})"
        self.assertEqual(str(feedback), expected_str)
    
    def test_feedback_all_categories(self):
        """Test: Alle Kategorien können verwendet werden."""
        categories = [
            Feedback.CATEGORY_BUG,
            Feedback.CATEGORY_IMPROVEMENT,
            Feedback.CATEGORY_DESIGN,
            Feedback.CATEGORY_RATING,
        ]
        
        for category in categories:
            feedback = Feedback.objects.create(
                app=self.app,
                user=self.user,
                category=category,
                comment=f'Test für {category}'
            )
            self.assertEqual(feedback.category, category)
    
    def test_feedback_rating_validation(self):
        """Test: Rating-Validierung funktioniert."""
        # Rating 1-5 sollte funktionieren
        for rating in [1, 2, 3, 4, 5]:
            feedback = Feedback.objects.create(
                app=self.app,
                user=self.user,
                comment='Test',
                rating=rating
            )
            feedback.full_clean()  # Sollte keine ValidationError werfen
        
        # Rating 0 sollte nicht funktionieren (wird durch Validator abgefangen)
        feedback = Feedback(
            app=self.app,
            user=self.user,
            comment='Test',
            rating=0
        )
        with self.assertRaises(ValidationError):
            feedback.full_clean()
        
        # Rating 6 sollte nicht funktionieren
        feedback = Feedback(
            app=self.app,
            user=self.user,
            comment='Test',
            rating=6
        )
        with self.assertRaises(ValidationError):
            feedback.full_clean()
    
    def test_feedback_cascade_delete_app(self):
        """Test: Feedback wird gelöscht wenn App gelöscht wird."""
        feedback = Feedback.objects.create(
            app=self.app,
            user=self.user,
            comment='Test'
        )
        feedback_id = feedback.id
        
        self.app.delete()
        
        self.assertFalse(Feedback.objects.filter(id=feedback_id).exists())
    
    def test_feedback_cascade_delete_user(self):
        """Test: Feedback wird gelöscht wenn Benutzer gelöscht wird."""
        feedback = Feedback.objects.create(
            app=self.app,
            user=self.user,
            comment='Test'
        )
        feedback_id = feedback.id
        
        self.user.delete()
        
        self.assertFalse(Feedback.objects.filter(id=feedback_id).exists())