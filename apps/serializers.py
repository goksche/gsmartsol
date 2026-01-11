"""
Django REST Framework Serializers für die API.
"""
from rest_framework import serializers
from .models import Feedback, App, User


class AppField(serializers.PrimaryKeyRelatedField):
    """Custom Field für App-Referenz mit Validierung."""
    def to_internal_value(self, data):
        """Konvertiert App-ID zu App-Objekt."""
        try:
            app_id = int(data)
            app = App.objects.get(pk=app_id)
            return app
        except (ValueError, TypeError):
            raise serializers.ValidationError('Ungültige App-ID.')
        except App.DoesNotExist:
            raise serializers.ValidationError('App existiert nicht.')


class FeedbackSerializer(serializers.ModelSerializer):
    """
    Serializer für Feedback-Model.
    """
    app = AppField(queryset=App.objects.all())
    app_id = serializers.IntegerField(source='app.id', read_only=True)
    app_name = serializers.CharField(source='app.name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = Feedback
        fields = [
            'id',
            'app',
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
    
    def validate_rating(self, value):
        """Validierung für Rating."""
        if value is not None and (value < 1 or value > 5):
            raise serializers.ValidationError('Bewertung muss zwischen 1 und 5 Sternen liegen.')
        return value
    
    def validate_comment(self, value):
        """Validierung für Kommentar."""
        if not value or not value.strip():
            raise serializers.ValidationError('Kommentar darf nicht leer sein.')
        return value.strip()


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