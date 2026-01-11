"""
Custom Authentication-Klassen für JWT mit Cookie-Support.
"""
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from django.conf import settings


class CookieJWTAuthentication(JWTAuthentication):
    """
    JWT-Authentifizierung die sowohl Header als auch Cookie-Support bietet.
    
    Diese Klasse erweitert die Standard-JWT-Authentifizierung um Cookie-Support.
    Cookies werden beim OTP-Login gesetzt und können für API-Anfragen verwendet werden.
    """
    
    def authenticate(self, request):
        """
        Authentifiziert den Benutzer über JWT-Token aus Header oder Cookie.
        
        Unterstützt:
        - Authorization Header: "Bearer <token>"
        - Cookie: access_token (wie beim OTP-Login gesetzt)
        """
        # Versuche zuerst Header-Authentifizierung
        header_token = self.get_header_token(request)
        if header_token:
            try:
                validated_token = self.get_validated_token(header_token)
                user = self.get_user(validated_token)
                return (user, validated_token)
            except TokenError:
                pass  # Versuche Cookie-Authentifizierung als Fallback
        
        # Versuche Cookie-Authentifizierung
        cookie_token = self.get_cookie_token(request)
        if cookie_token:
            try:
                validated_token = self.get_validated_token(cookie_token)
                user = self.get_user(validated_token)
                return (user, validated_token)
            except TokenError:
                pass
        
        return None
    
    def get_header_token(self, request):
        """Holt JWT-Token aus Authorization-Header."""
        raw_token = self.get_raw_header_token(request)
        if raw_token is None:
            return None
        return raw_token
    
    def get_raw_header_token(self, request):
        """Holt rohen Token aus Authorization-Header."""
        header = self.get_header(request)
        if header is None:
            return None
        
        # Header-Format: "Bearer <token>"
        parts = header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return None
        
        return parts[1]
    
    def get_cookie_token(self, request):
        """Holt JWT-Token aus Cookie."""
        cookie_name = getattr(settings, 'SIMPLE_JWT', {}).get('AUTH_COOKIE', 'access_token')
        return request.COOKIES.get(cookie_name)