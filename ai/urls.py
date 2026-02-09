# ============================================
# ai/urls.py - TO'LIQ YANGILANGAN
# ============================================
from django.urls import path
from .views import (
    # Kategoriyalar
    CategoryListView,
    
    # Chat
    ChatView,
    QuickChatView,
    
    # Motivatsiya
    RefreshMotivationView,
    
    # User Story (YANGI!)
    UserStoryView,
    UserStoryHistoryView,
)

app_name = 'ai'

urlpatterns = [
    # ==========================================
    # KATEGORIYALAR
    # ==========================================
    path('categories/', CategoryListView.as_view(), name='categories'),
    
    # ==========================================
    # CHAT
    # ==========================================
    path('chat/<int:category_id>/', ChatView.as_view(), name='chat'),
    path('quick-chat/<int:category_id>/', QuickChatView.as_view(), name='quick-chat'),
    
    # ==========================================
    # MOTIVATSIYA
    # ==========================================
    path('refresh-motivation/', RefreshMotivationView.as_view(), name='refresh-motivation'),
    
    # ==========================================
    # USER STORY (YANGI!)
    # ==========================================
    path('story/', UserStoryView.as_view(), name='story'),
    path('story/history/', UserStoryHistoryView.as_view(), name='story-history'),
]