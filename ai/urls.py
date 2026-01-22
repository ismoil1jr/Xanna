# ============================================
# ai/urls.py - API ENDPOINTS
# ============================================
from django.urls import path
from .views import (
    HomeView,
    CategoryListView,
    ChatView,
)

app_name = 'ai'

urlpatterns = [
    # ==========================================
    # HOME
    # ==========================================
    # GET /api/ai/home/ - Bosh sahifa
    path('home/', HomeView.as_view(), name='home'),
    
    # ==========================================
    # CATEGORIES
    # ==========================================
    # GET /api/ai/categories/ - Kategoriyalar ro'yxati
    path('categories/', CategoryListView.as_view(), name='categories'),
    
    # ==========================================
    # CHAT
    # ==========================================
    # GET    /api/ai/chat/{id}/ - Yangi conversation yaratish
    # POST   /api/ai/chat/{id}/ - Xabar yuborish
    # DELETE /api/ai/chat/{id}/ - Chat tugatish (ixtiyoriy)
    path('chat/<int:category_id>/', ChatView.as_view(), name='chat'),
    
    # ==========================================
    # ⚠️ HISTORY YO'Q - User uchun
    # Barcha chatlar faqat ADMIN PANEL da ko'rinadi
    # ==========================================
]