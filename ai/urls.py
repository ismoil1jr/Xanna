# ============================================
# ai/urls.py - COMPLETE WITH MOTIVATIONS
# ============================================
from django.urls import path
from .views import (
    # Kategoriyalar
    CategoryListView,
    
    # Chat
    ChatView,
    QuickChatView,
    
    # Motivatsiya (YANGILANGAN!)
    RefreshMotivationView,  # AI motivation (old)
    DailyMotivationView,    # Static motivation (NEW!)
    
    # User Story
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
    # OLD (AI generated - optional)
    path('refresh-motivation/', RefreshMotivationView.as_view(), name='refresh-motivation'),
    
    # NEW (Static - 500 ta gap, har kuni 4 ta random)
    path('daily-motivation/', DailyMotivationView.as_view(), name='daily-motivation'),
    
    # ==========================================
    # USER STORY
    # ==========================================
    path('story/', UserStoryView.as_view(), name='story'),
    path('story/history/', UserStoryHistoryView.as_view(), name='story-history'),
]