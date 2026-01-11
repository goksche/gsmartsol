"""
Django REST Framework API Views für Feedback.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import Feedback, App
from .serializers import FeedbackSerializer, FeedbackListSerializer


class FeedbackViewSet(viewsets.ModelViewSet):
    """
    ViewSet für Feedback-API mit JWT-Authentifizierung.
    
    Endpunkte:
    - POST /api/feedback/ - Erstellt neues Feedback (erfordert Authentifizierung)
    - GET /api/feedback/ - Liste aller Feedbacks (erfordert Authentifizierung)
    - GET /api/feedback/{id}/ - Details eines Feedbacks (erfordert Authentifizierung)
    - GET /api/feedback/?app_id={id} - Filter Feedbacks nach App-ID
    - GET /api/feedback/?category={category} - Filter Feedbacks nach Kategorie
    """
    permission_classes = [IsAuthenticated]
    serializer_class = FeedbackSerializer
    
    def get_queryset(self):
        """
        Gibt Feedbacks zurück, die für den aktuellen Benutzer sichtbar sind.
        - Admins sehen alle Feedbacks
        - Normale Benutzer sehen nur ihre eigenen Feedbacks
        """
        user = self.request.user
        
        queryset = Feedback.objects.select_related('app', 'user').all()
        
        # Admins sehen alle Feedbacks
        if not user.is_admin():
            # Normale Benutzer sehen nur ihre eigenen Feedbacks
            queryset = queryset.filter(user=user)
        
        # Filter nach App-ID (Query-Parameter)
        app_id = self.request.query_params.get('app_id', None)
        if app_id:
            try:
                app = App.objects.get(pk=app_id)
                queryset = queryset.filter(app=app)
            except App.DoesNotExist:
                queryset = queryset.none()
        
        # Filter nach Kategorie (Query-Parameter)
        category = self.request.query_params.get('category', None)
        if category:
            queryset = queryset.filter(category=category)
        
        return queryset.order_by('-created_at')
    
    def get_serializer_class(self):
        """Verwendet List-Serializer für Listen-Ansicht."""
        if self.action == 'list':
            return FeedbackListSerializer
        return FeedbackSerializer
    
    def perform_create(self, serializer):
        """
        Erstellt ein neues Feedback und setzt den Benutzer automatisch.
        """
        # Setze den aktuellen Benutzer
        serializer.save(user=self.request.user)
    
    def create(self, request, *args, **kwargs):
        """
        Erstellt neues Feedback.
        
        Erforderliche Felder:
        - app (ID der App)
        - comment (Text)
        - category (optional, default: 'rating')
        - rating (optional, 1-5)
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        headers = self.get_success_headers(serializer.data)
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )
    
    @action(detail=False, methods=['get'])
    def my_feedback(self, request):
        """
        Gibt alle Feedbacks des aktuellen Benutzers zurück.
        GET /api/feedback/my_feedback/
        """
        feedbacks = self.get_queryset().filter(user=request.user)
        serializer = self.get_serializer(feedbacks, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def app_feedback(self, request):
        """
        Gibt alle Feedbacks für eine spezifische App zurück.
        GET /api/feedback/app_feedback/?app_id={id}
        """
        app_id = request.query_params.get('app_id', None)
        if not app_id:
            return Response(
                {'error': 'app_id Parameter ist erforderlich.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            app = App.objects.get(pk=app_id)
        except App.DoesNotExist:
            return Response(
                {'error': 'App existiert nicht.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        feedbacks = self.get_queryset().filter(app=app)
        serializer = self.get_serializer(feedbacks, many=True)
        return Response(serializer.data)