# ============================================
# users/router.py - TO'G'RILANGAN
# ============================================
from django.urls import path
from .views import (
    RegisterAPIView,
    LogoutAPIView,
    MeAPIView,
    ProfileImageUploadView,
    ProfileImageDeleteView,
    ChangePasswordView,
    AccountDeactivateView,
    AccountDeleteView,
    HomeAPIView,
)

app_name = 'users'

urlpatterns = [
    # ==========================================
    # HOME (Landing + Auth page)
    # ==========================================
    path('', HomeAPIView.as_view(), name='home'),  # ← /api/home/
    
    # ==========================================
    # AUTH
    # ==========================================
    path('register/', RegisterAPIView.as_view(), name='register'),
    path('logout/', LogoutAPIView.as_view(), name='logout'),
    
    # ==========================================
    # PROFILE
    # ==========================================
    path('me/', MeAPIView.as_view(), name='me'),
    
    # ==========================================
    # PROFILE IMAGE
    # ==========================================
    path('me/image/', ProfileImageUploadView.as_view(), name='image-upload'),
    path('me/image/delete/', ProfileImageDeleteView.as_view(), name='image-delete'),
    
    # ==========================================
    # PASSWORD
    # ==========================================
    path('me/change-password/', ChangePasswordView.as_view(), name='change-password'),
    
    # ==========================================
    # ACCOUNT
    # ==========================================
    path('me/deactivate/', AccountDeactivateView.as_view(), name='deactivate'),
    path('me/delete/', AccountDeleteView.as_view(), name='delete'),
]