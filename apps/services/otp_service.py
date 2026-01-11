"""
OTP-Service für Einmal-Passwort-Generierung und -Versand.
"""
import random
import string
from datetime import timedelta
from django.core.cache import cache
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.template.loader import render_to_string


class OTPService:
    """
    Service für OTP-Generierung, -Versand und -Validierung.
    """
    
    OTP_LENGTH = 6
    OTP_EXPIRY_MINUTES = 10
    OTP_MAX_ATTEMPTS = 3
    
    @classmethod
    def generate_otp(cls):
        """Generiert einen 6-stelligen numerischen OTP."""
        return ''.join(random.choices(string.digits, k=cls.OTP_LENGTH))
    
    @classmethod
    def send_otp_email(cls, email, otp_code):
        """
        Sendet OTP per E-Mail.
        
        Args:
            email: E-Mail-Adresse des Empfängers
            otp_code: Der zu versendende OTP-Code
            
        Returns:
            bool: True wenn erfolgreich, False bei Fehler
        """
        try:
            subject = 'Ihr OTP-Code für GSMartsol'
            message = f"""
Ihr Einmal-Passwort (OTP) für GSMartsol lautet:

{otp_code}

Dieser Code ist 10 Minuten gültig.

Wenn Sie diesen Code nicht angefordert haben, ignorieren Sie diese E-Mail bitte.

---
GSMartsol Plattform
"""
            
            # Verwende SMTP-Konfiguration aus Settings
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            return True
        except Exception as e:
            # Log error (wenn logging konfiguriert ist)
            print(f"Fehler beim Versenden der OTP-E-Mail: {e}")
            return False
    
    @classmethod
    def store_otp(cls, email, otp_code):
        """
        Speichert OTP im Cache mit Ablaufzeit.
        
        Args:
            email: E-Mail-Adresse (als Key)
            otp_code: Der OTP-Code
        """
        cache_key = f"otp:{email}"
        expiry_seconds = cls.OTP_EXPIRY_MINUTES * 60
        cache.set(cache_key, {
            'code': otp_code,
            'attempts': 0,
            'created_at': timezone.now().isoformat(),
        }, timeout=expiry_seconds)
    
    @classmethod
    def verify_otp(cls, email, otp_code):
        """
        Validiert einen OTP-Code.
        
        Args:
            email: E-Mail-Adresse
            otp_code: Der zu prüfende OTP-Code
            
        Returns:
            tuple: (success: bool, message: str)
        """
        cache_key = f"otp:{email}"
        otp_data = cache.get(cache_key)
        
        if not otp_data:
            return False, "OTP abgelaufen oder nicht gefunden. Bitte fordern Sie einen neuen OTP an."
        
        # Prüfe Anzahl der Versuche
        if otp_data.get('attempts', 0) >= cls.OTP_MAX_ATTEMPTS:
            cache.delete(cache_key)
            return False, "Zu viele fehlgeschlagene Versuche. Bitte fordern Sie einen neuen OTP an."
        
        # Prüfe Code
        if otp_data.get('code') != otp_code:
            otp_data['attempts'] = otp_data.get('attempts', 0) + 1
            cache.set(cache_key, otp_data, timeout=cache.ttl(cache_key))
            remaining_attempts = cls.OTP_MAX_ATTEMPTS - otp_data['attempts']
            return False, f"Ungültiger OTP-Code. Noch {remaining_attempts} Versuch(e) übrig."
        
        # Code ist korrekt - lösche OTP aus Cache
        cache.delete(cache_key)
        return True, "OTP erfolgreich validiert."
    
    @classmethod
    def generate_and_send_otp(cls, email):
        """
        Generiert einen OTP und sendet ihn per E-Mail.
        
        Args:
            email: E-Mail-Adresse
            
        Returns:
            tuple: (success: bool, otp_code: str oder None, message: str)
        """
        otp_code = cls.generate_otp()
        cls.store_otp(email, otp_code)
        
        success = cls.send_otp_email(email, otp_code)
        
        if success:
            return True, None, f"OTP wurde an {email} gesendet."
        else:
            return False, None, "Fehler beim Versenden der E-Mail. Bitte versuchen Sie es später erneut."
    
    @classmethod
    def delete_otp(cls, email):
        """Löscht gespeicherten OTP für eine E-Mail-Adresse."""
        cache_key = f"otp:{email}"
        cache.delete(cache_key)
