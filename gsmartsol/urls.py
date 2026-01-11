"""
URL configuration for gsmartsol project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.views import home, dashboard
from apps.views_auth import login_request_otp, login_verify_otp, logout_view
from apps.api_views import FeedbackViewSet

# Konfiguriere Admin-Site Header
admin.site.site_header = settings.ADMIN_SITE_HEADER
admin.site.site_title = settings.ADMIN_SITE_TITLE
admin.site.index_title = settings.ADMIN_SITE_INDEX_TITLE

# Überschreibe Admin-Login-View, um OTP-Login zu verwenden
admin.site.login = login_request_otp

# REST Framework Router
router = DefaultRouter()
router.register(r'feedback', FeedbackViewSet, basename='feedback')

urlpatterns = [
    path('', home, name='home'),
    path('dashboard/', dashboard, name='dashboard'),
    path('admin/', admin.site.urls),
    path('login/', login_request_otp, name='login_request_otp'),
    path('login/verify/', login_verify_otp, name='login_verify_otp'),
    path('logout/', logout_view, name='logout'),
    
    # API-Endpunkte
    path('api/', include(router.urls)),
    
    # JWT Token-Endpunkte (für API-Authentifizierung)
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
