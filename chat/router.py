from django.urls import path
from .views import (
    CategoryListAPIView,
    StartChatAPIView,
    MessageCreateAPIView,
)

urlpatterns = [
    path("categories/", CategoryListAPIView.as_view()),
    path("start/<slug:category_slug>/", StartChatAPIView.as_view()),
    path("message/<int:session_id>/69594f31-792c-8331-84d4-d8e3926e8b07/", MessageCreateAPIView.as_view()),
    
]
