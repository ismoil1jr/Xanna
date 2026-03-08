from django.urls import path
from .views import FCMTokenView, BirthdayCheckView

urlpatterns = [
    path('fcm-token/', FCMTokenView.as_view(),    name='fcm_token'),
    path('check/',     BirthdayCheckView.as_view(), name='birthday_check'),
]