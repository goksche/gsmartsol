"""
Django REST Framework Serializers für die API.
"""
from rest_framework import serializers
from .models import Feedback, App, User


class FeedbackSerializer(serializers.ModelSerializer):
    """
    Serializer für Feedback-Model.
    """
    app_id = serializers.IntegerField(source='app.id', read_only=True)
    app_name = serializers.CharField(source='app.name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = Feedback
        fields = [
            'id',
            'app_id',
            'app_name',
            'user',
            'user_email',
            'category',
            'category_display',
            'comment',
            'rating',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def validate(self, data):
        """Zusätzliche Validierung für Feedback-Daten."""
        # App muss existieren
        app = data.get('app')
        if app and not isinstance(app, App):
            app_id = data.get('app')
            try:
                app = App.objects.get(pk=app_id)
                data['app'] = app
            except App.DoesNotExist:
                raise serializers.ValidationError({'app': 'App existiert nicht.'})
        
        # Rating-Validierung
        rating = data.get('rating')
        if rating is not None and (rating < 1 or rating > 5):
            raise serializers.ValidationError({'rating': 'Bewertung muss zwischen 1 und 5 Sternen liegen.'})
        
        # Kommentar darf nicht leer sein
        comment = data.get('comment', '').strip()
        if not comment:
            raise serializers.ValidationError({'comment': 'Kommentar darf nicht leer sein.'})
        
        return data


class FeedbackListSerializer(serializers.ModelSerializer):
    """
    Lightweight Serializer für Feedback-Liste (ohne vollständige App-Details).
    """
    app_name = serializers.CharField(source='app.name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = Feedback
        fields = [
            'id',
            'app_name',
            'user_email',
            'category',
            'category_display',
            'comment',
            'rating',
            'created_at',
        ]