"""
Unit Tests für Feedback-Serializer.
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.exceptions import ValidationError
from apps.models import Feedback, App
from apps.serializers import FeedbackSerializer, FeedbackListSerializer

User = get_user_model()


class FeedbackSerializerTest(TestCase):
    """Tests für FeedbackSerializer."""
    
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
        
        self.feedback = Feedback.objects.create(
            app=self.app,
            user=self.user,
            category=Feedback.CATEGORY_RATING,
            comment='Sehr gute App!',
            rating=5
        )
    
    def test_feedback_serializer_fields(self):
        """Test: Serializer enthält alle erwarteten Felder."""
        serializer = FeedbackSerializer(self.feedback)
        data = serializer.data
        
        expected_fields = [
            'id', 'app_id', 'app_name', 'user', 'user_email',
            'category', 'category_display', 'comment', 'rating',
            'created_at', 'updated_at'
        ]
        
        for field in expected_fields:
            self.assertIn(field, data)
    
    def test_feedback_serializer_read_only_fields(self):
        """Test: Read-only Felder können nicht geschrieben werden."""
        serializer = FeedbackSerializer(self.feedback, data={
            'id': 999,
            'user': 999,
            'created_at': '2020-01-01T00:00:00Z'
        }, partial=True)
        
        # Read-only Felder sollten ignoriert werden
        self.assertTrue(serializer.is_valid())
        self.assertNotEqual(serializer.validated_data.get('id'), 999)
    
    def test_feedback_serializer_create_valid(self):
        """Test: Serializer kann gültiges Feedback erstellen."""
        serializer = FeedbackSerializer(data={
            'app': self.app.id,
            'category': Feedback.CATEGORY_IMPROVEMENT,
            'comment': 'Guter Verbesserungsvorschlag',
            'rating': 4
        })
        
        self.assertTrue(serializer.is_valid())
    
    def test_feedback_serializer_create_invalid_rating(self):
        """Test: Serializer validiert Rating."""
        serializer = FeedbackSerializer(data={
            'app': self.app.id,
            'comment': 'Test',
            'rating': 6  # Ungültig (max 5)
        })
        
        self.assertFalse(serializer.is_valid())
        self.assertIn('rating', serializer.errors)
    
    def test_feedback_serializer_create_empty_comment(self):
        """Test: Serializer validiert leeren Kommentar."""
        serializer = FeedbackSerializer(data={
            'app': self.app.id,
            'comment': '   ',  # Nur Leerzeichen
        })
        
        self.assertFalse(serializer.is_valid())
        self.assertIn('comment', serializer.errors)
    
    def test_feedback_serializer_create_invalid_app(self):
        """Test: Serializer validiert App-Existenz."""
        serializer = FeedbackSerializer(data={
            'app': 99999,  # Nicht existierende App
            'comment': 'Test'
        })
        
        self.assertFalse(serializer.is_valid())
        self.assertIn('app', serializer.errors)
    
    def test_feedback_list_serializer(self):
        """Test: FeedbackListSerializer enthält weniger Felder."""
        serializer = FeedbackListSerializer(self.feedback)
        data = serializer.data
        
        # List-Serializer sollte weniger Felder haben
        self.assertIn('id', data)
        self.assertIn('app_name', data)
        self.assertIn('user_email', data)
        self.assertIn('category', data)
        self.assertIn('comment', data)
        self.assertIn('created_at', data)
        
        # Sollte nicht haben:
        self.assertNotIn('updated_at', data)
        self.assertNotIn('app_id', data)