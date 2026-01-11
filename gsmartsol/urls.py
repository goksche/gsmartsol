"""
URL configuration for gsmartsol project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.views import home
from apps.views_auth import login_request_otp, login_verify_otp, logout_view

# Konfiguriere Admin-Site Header
admin.site.site_header = settings.ADMIN_SITE_HEADER
admin.site.site_title = settings.ADMIN_SITE_TITLE
admin.site.index_title = settings.ADMIN_SITE_INDEX_TITLE

# Überschreibe Admin-Login-View, um OTP-Login zu verwenden
admin.site.login = login_request_otp

urlpatterns = [
    path('', home, name='home'),
    path('admin/', admin.site.urls),
    path('login/', login_request_otp, name='login_request_otp'),
    path('login/verify/', login_verify_otp, name='login_verify_otp'),
    path('logout/', logout_view, name='logout'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
