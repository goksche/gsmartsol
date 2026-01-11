"""
Authentifizierungs-Views für OTP-basiertes Login.
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, get_user_model
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.http import JsonResponse
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from apps.models import WhitelistedEmail
from apps.services.otp_service import OTPService

User = get_user_model()


def login_required_or_redirect(view_func):
    """Decorator der zur Login-Seite weiterleitet wenn bereits eingeloggt."""
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('admin:index')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    wrapper.__doc__ = view_func.__doc__
    return wrapper


@login_required_or_redirect
@require_http_methods(["GET", "POST"])
def login_request_otp(request):
    """
    Login-View: E-Mail-Eingabe und OTP-Anfrage.
    """
    if request.user.is_authenticated:
        return redirect('admin:index')
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        
        if not email:
            messages.error(request, 'Bitte geben Sie eine E-Mail-Adresse ein.')
            return render(request, 'auth/login.html', {'email': email})
        
        # Prüfe Whitelist
        if not WhitelistedEmail.is_email_whitelisted(email):
            messages.error(request, 'Diese E-Mail-Adresse ist nicht für die Anmeldung freigegeben.')
            return render(request, 'auth/login.html', {'email': email})
        
        # Prüfe ob Benutzer existiert, sonst erstelle ihn
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email,
                'is_active': True,
            }
        )
        
        # Generiere und sende OTP
        success, _, message = OTPService.generate_and_send_otp(email)
        
        if success:
            # Speichere E-Mail in Session für OTP-Verifikation
            request.session['otp_email'] = email
            request.session['otp_requested'] = True
            messages.success(request, message)
            return redirect('login_verify_otp')
        else:
            messages.error(request, message)
            return render(request, 'auth/login.html', {'email': email})
    
    return render(request, 'auth/login.html')


@login_required_or_redirect
@require_http_methods(["GET", "POST"])
def login_verify_otp(request):
    """
    OTP-Verifikation und JWT-Token-Generierung.
    """
    # Prüfe ob OTP angefordert wurde
    if not request.session.get('otp_requested') or not request.session.get('otp_email'):
        messages.warning(request, 'Bitte fordern Sie zuerst einen OTP-Code an.')
        return redirect('login_request_otp')
    
    email = request.session.get('otp_email')
    
    if request.method == 'POST':
        otp_code = request.POST.get('otp', '').strip()
        
        if not otp_code:
            messages.error(request, 'Bitte geben Sie den OTP-Code ein.')
            return render(request, 'auth/login_verify.html', {'email': email})
        
        # Verifiziere OTP
        success, message = OTPService.verify_otp(email, otp_code)
        
        if success:
            # Hole Benutzer
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                messages.error(request, 'Benutzer nicht gefunden.')
                return redirect('login_request_otp')
            
            # Logge Benutzer ein (Session-basiert)
            login(request, user)
            
            # Generiere JWT-Token und setze als Cookie
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            # Setze Cookies
            response = redirect('admin:index')
            response.set_cookie(
                'access_token',
                access_token,
                max_age=60 * 60,  # 1 Stunde
                httponly=True,
                secure=not request.get_host().startswith('localhost') and not request.get_host().startswith('127.0.0.1'),
                samesite='Lax'
            )
            response.set_cookie(
                'refresh_token',
                refresh_token,
                max_age=60 * 60 * 24 * 7,  # 7 Tage
                httponly=True,
                secure=not request.get_host().startswith('localhost') and not request.get_host().startswith('127.0.0.1'),
                samesite='Lax'
            )
            
            # Lösche Session-Daten
            del request.session['otp_email']
            del request.session['otp_requested']
            
            messages.success(request, 'Erfolgreich angemeldet!')
            return response
        else:
            messages.error(request, message)
            return render(request, 'auth/login_verify.html', {'email': email})
    
    # Maskiere E-Mail für Anzeige (z.B. a***@example.com)
    email_masked = email.split('@')[0][:1] + '***@' + email.split('@')[1] if '@' in email else email
    
    return render(request, 'auth/login_verify.html', {'email': email_masked, 'email_full': email})


@login_required
@require_http_methods(["POST"])
def logout_view(request):
    """
    Logout-View: Löscht Session und JWT-Cookies.
    """
    from django.contrib.auth import logout
    
    logout(request)
    
    response = redirect('login_request_otp')
    response.delete_cookie('access_token')
    response.delete_cookie('refresh_token')
    
    messages.success(request, 'Erfolgreich abgemeldet!')
    return response
