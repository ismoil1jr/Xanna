# ============================================
# xanna/urls.py - TO'G'RILANGAN
# ============================================
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView



urlpatterns = [
    # ==========================================
    # ADMIN
    # ==========================================
    path("admin/", admin.site.urls),
    
    # ==========================================
    # AUTH (JWT)
    # ==========================================
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # OAuth (Google)
    path('accounts/', include('allauth.urls')),
    
    # ==========================================
    # MAIN APPS
    # ==========================================
    path("", include("users.router")),        # /api/home/, /api/register/, /api/me/
    path("api/ai/", include("ai.urls")),          # /api/ai/categories/, /api/ai/quick-chat/
    path("api/tariffs/", include("tariffs.router")),  # /api/tariffs/
    
    # ==========================================
    # PAYMENT
    # ==========================================
    path('api/click/', include('payment_click.urls')),
    path('api/payme/', include('payment_payme.urls')),
    
    # ==========================================
    # OTHER
    # ==========================================
    path("api/shop/", include("shop.urls")),

    # ==========================================
    # FACE AUTH
    # ==========================================
    path("face-auth/", include("face_auth.urls")),


    # swagger
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('swagger/', SpectacularSwaggerView.as_view(url_name='schema')),
]

# ==========================================
# STATIC & MEDIA
# ==========================================
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

