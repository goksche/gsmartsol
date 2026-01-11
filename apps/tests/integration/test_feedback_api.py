"""
Integration Tests für Feedback-API.
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from apps.models import Feedback, App

User = get_user_model()


class FeedbackAPITest(TestCase):
    """Integration Tests für Feedback-API."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.client = APIClient()
        
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='testpass123'
        )
        
        self.user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='testpass123'
        )
        
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        
        self.app = App.objects.create(
            name='Test App',
            container_name='test-app-1',
            port=8000,
            created_by=self.admin_user
        )
        
        self.feedback1 = Feedback.objects.create(
            app=self.app,
            user=self.user1,
            category=Feedback.CATEGORY_RATING,
            comment='Gute App!',
            rating=5
        )
        
        self.feedback2 = Feedback.objects.create(
            app=self.app,
            user=self.user2,
            category=Feedback.CATEGORY_BUG,
            comment='Bug gefunden'
        )
    
    def _get_jwt_token(self, user):
        """Hilfsfunktion: Generiert JWT-Token für Benutzer."""
        refresh = RefreshToken.for_user(user)
        return str(refresh.access_token)
    
    def test_create_feedback_authenticated(self):
        """Test: Authentifizierter Benutzer kann Feedback erstellen."""
        token = self._get_jwt_token(self.user1)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        url = reverse('feedback-list')
        data = {
            'app': self.app.id,
            'category': Feedback.CATEGORY_IMPROVEMENT,
            'comment': 'Verbesserungsvorschlag',
            'rating': 4
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Feedback.objects.count(), 3)
        
        feedback = Feedback.objects.latest('created_at')
        self.assertEqual(feedback.user, self.user1)
        self.assertEqual(feedback.app, self.app)
        self.assertEqual(feedback.comment, 'Verbesserungsvorschlag')
    
    def test_create_feedback_unauthenticated(self):
        """Test: Nicht-authentifizierter Benutzer kann kein Feedback erstellen."""
        url = reverse('feedback-list')
        data = {
            'app': self.app.id,
            'comment': 'Test'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Feedback.objects.count(), 2)  # Keine neuen Feedbacks
    
    def test_list_feedback_authenticated(self):
        """Test: Authentifizierter Benutzer kann Feedbacks auflisten."""
        token = self._get_jwt_token(self.user1)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        url = reverse('feedback-list')
        response = self.client.get(url, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Benutzer sollte nur sein eigenes Feedback sehen (kein Admin)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], self.feedback1.id)
    
    def test_list_feedback_admin(self):
        """Test: Admin kann alle Feedbacks sehen."""
        token = self._get_jwt_token(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        url = reverse('feedback-list')
        response = self.client.get(url, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Admin sollte alle Feedbacks sehen
        self.assertEqual(len(response.data['results']), 2)
    
    def test_filter_feedback_by_app(self):
        """Test: Filter Feedbacks nach App-ID."""
        app2 = App.objects.create(
            name='Test App 2',
            container_name='test-app-2',
            port=8001,
            created_by=self.admin_user
        )
        
        Feedback.objects.create(
            app=app2,
            user=self.user1,
            comment='Feedback für App 2'
        )
        
        token = self._get_jwt_token(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        url = reverse('feedback-list')
        response = self.client.get(url, {'app_id': self.app.id}, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Sollte nur Feedbacks für app zurückgeben
        self.assertEqual(len(response.data['results']), 2)
        for feedback_data in response.data['results']:
            self.assertEqual(feedback_data['app_name'], self.app.name)
    
    def test_filter_feedback_by_category(self):
        """Test: Filter Feedbacks nach Kategorie."""
        token = self._get_jwt_token(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        url = reverse('feedback-list')
        response = self.client.get(url, {'category': Feedback.CATEGORY_BUG}, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Sollte nur Bug-Reports zurückgeben
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['category'], Feedback.CATEGORY_BUG)
    
    def test_my_feedback_endpoint(self):
        """Test: my_feedback Endpoint gibt nur eigene Feedbacks zurück."""
        token = self._get_jwt_token(self.user1)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        url = reverse('feedback-my-feedback')
        response = self.client.get(url, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], self.feedback1.id)
    
    def test_app_feedback_endpoint(self):
        """Test: app_feedback Endpoint gibt Feedbacks für spezifische App zurück."""
        token = self._get_jwt_token(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        url = reverse('feedback-app-feedback')
        response = self.client.get(url, {'app_id': self.app.id}, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
    
    def test_feedback_detail_view(self):
        """Test: Detail-Ansicht für einzelnes Feedback."""
        token = self._get_jwt_token(self.user1)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        url = reverse('feedback-detail', kwargs={'pk': self.feedback1.id})
        response = self.client.get(url, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.feedback1.id)
        self.assertEqual(response.data['comment'], self.feedback1.comment)
    
    def test_cookie_authentication(self):
        """Test: API funktioniert mit Cookie-basierter Authentifizierung."""
        # Simuliere Cookie-basierte Authentifizierung
        token = self._get_jwt_token(self.user1)
        
        # Setze Cookie direkt
        self.client.cookies['access_token'] = token
        
        url = reverse('feedback-list')
        response = self.client.get(url, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)