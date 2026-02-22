# ============================================
# users/router.py - UNIFIED IMAGE ENDPOINT
# ============================================
from django.urls import path
from .views import (
    RegisterAPIView,
    LogoutAPIView,
    MeAPIView,
    ProfileImageView,  # ✅ UNIFIED!
    ChangePasswordView,
    AccountDeactivateView,
    AccountDeleteView,
    HomeAPIView,
    # Kontent,
    KontentListView,
)

app_name = 'users'

urlpatterns = [
    # ==========================================
    # HOME
    # ==========================================
    path('', HomeAPIView.as_view(), name='home'),
    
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
    # PROFILE IMAGE - UNIFIED! ✅
    # POST = upload, PATCH = update, DELETE = remove
    # ==========================================
    path('me/image/', ProfileImageView.as_view(), name='profile-image'),
    
    # ==========================================
    # PASSWORD
    # ==========================================
    path('me/change-password/', ChangePasswordView.as_view(), name='change-password'),
    
    # ==========================================
    # ACCOUNT
    # ==========================================
    path('me/deactivate/', AccountDeactivateView.as_view(), name='deactivate'),
    path('me/delete/', AccountDeleteView.as_view(), name='delete'),


        # ==========================================
    # KONTENT (PUBLIC - NO AUTH REQUIRED)
    # ==========================================
    path('kontent/', KontentListView.as_view(), name='kontent-list'),

]