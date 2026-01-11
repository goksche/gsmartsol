"""
E2E Tests für Feedback-API Workflow.
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from apps.models import Feedback, App, WhitelistedEmail
from apps.services.otp_service import OTPService

User = get_user_model()


class FeedbackAPIE2ETest(TestCase):
    """E2E Tests für kompletten Feedback-API-Workflow."""
    
    def setUp(self):
        """Setzt Test-Daten vor."""
        self.client = Client()
        self.api_client = APIClient()
        
        # Erstelle Benutzer
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Whiteliste E-Mail
        WhitelistedEmail.objects.create(
            email='test@example.com',
            is_active=True
        )
        
        # Erstelle App
        self.app = App.objects.create(
            name='Test App',
            container_name='test-app-1',
            port=8000,
            created_by=self.user
        )
    
    def test_complete_feedback_workflow(self):
        """
        Test: Kompletter Workflow von Login bis Feedback-Erstellung.
        
        1. OTP-Login durchführen
        2. JWT-Token aus Cookie erhalten
        3. Feedback über API erstellen
        4. Feedback über API abrufen
        """
        # Schritt 1: OTP anfordern
        email = 'test@example.com'
        OTPService.generate_otp(email)
        
        # Schritt 2: OTP verifizieren (simuliert)
        # In echten E2E-Tests würde hier der OTP-Code aus E-Mail gelesen
        # Für Tests verwenden wir direkt JWT-Token
        
        # Generiere JWT-Token direkt
        refresh = RefreshToken.for_user(self.user)
        access_token = str(refresh.access_token)
        
        # Schritt 3: Feedback über API erstellen mit JWT-Token
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        url = reverse('feedback-list')
        data = {
            'app': self.app.id,
            'category': Feedback.CATEGORY_RATING,
            'comment': 'Sehr gute App!',
            'rating': 5
        }
        
        response = self.api_client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Feedback.objects.count(), 1)
        
        feedback = Feedback.objects.first()
        self.assertEqual(feedback.user, self.user)
        self.assertEqual(feedback.app, self.app)
        self.assertEqual(feedback.rating, 5)
        
        # Schritt 4: Feedback über API abrufen
        response = self.api_client.get(url, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], feedback.id)
        
        # Schritt 5: Feedback-Details abrufen
        detail_url = reverse('feedback-detail', kwargs={'pk': feedback.id})
        response = self.api_client.get(detail_url, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['comment'], 'Sehr gute App!')
        self.assertEqual(response.data['rating'], 5)
    
    def test_feedback_workflow_with_cookie(self):
        """Test: Feedback-Workflow mit Cookie-basierter Authentifizierung."""
        # Generiere JWT-Token
        refresh = RefreshToken.for_user(self.user)
        access_token = str(refresh.access_token)
        
        # Setze Cookie
        self.api_client.cookies['access_token'] = access_token
        
        # Erstelle Feedback
        url = reverse('feedback-list')
        data = {
            'app': self.app.id,
            'comment': 'Test mit Cookie-Auth',
            'rating': 4
        }
        
        response = self.api_client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Abrufe Feedbacks
        response = self.api_client.get(url, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_multiple_feedbacks_workflow(self):
        """Test: Mehrere Feedbacks erstellen und filtern."""
        # Erstelle zweite App
        app2 = App.objects.create(
            name='Test App 2',
            container_name='test-app-2',
            port=8001,
            created_by=self.user
        )
        
        # Generiere JWT-Token
        refresh = RefreshToken.for_user(self.user)
        access_token = str(refresh.access_token)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        url = reverse('feedback-list')
        
        # Erstelle Feedback für App 1
        data1 = {
            'app': self.app.id,
            'category': Feedback.CATEGORY_RATING,
            'comment': 'Feedback für App 1',
            'rating': 5
        }
        response = self.api_client.post(url, data1, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Erstelle Feedback für App 2
        data2 = {
            'app': app2.id,
            'category': Feedback.CATEGORY_BUG,
            'comment': 'Bug in App 2'
        }
        response = self.api_client.post(url, data2, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Filter nach App 1
        response = self.api_client.get(url, {'app_id': self.app.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['app_name'], self.app.name)
        
        # Filter nach Kategorie
        response = self.api_client.get(url, {'category': Feedback.CATEGORY_BUG}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['category'], Feedback.CATEGORY_BUG)
    
    def test_feedback_validation_errors(self):
        """Test: Validierungsfehler werden korrekt behandelt."""
        refresh = RefreshToken.for_user(self.user)
        access_token = str(refresh.access_token)
        self.api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        url = reverse('feedback-list')
        
        # Test: Ungültiges Rating
        data = {
            'app': self.app.id,
            'comment': 'Test',
            'rating': 6  # Ungültig (max 5)
        }
        response = self.api_client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('rating', response.data)
        
        # Test: Leerer Kommentar
        data = {
            'app': self.app.id,
            'comment': '   '
        }
        response = self.api_client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('comment', response.data)
        
        # Test: Nicht existierende App
        data = {
            'app': 99999,
            'comment': 'Test'
        }
        response = self.api_client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)