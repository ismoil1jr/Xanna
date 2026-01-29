# ============================================
# payment_payme/urls.py
# ============================================
from django.urls import path
from .views import PaymePayView, PaymeWebhookAPIView

app_name = 'payment_payme'

urlpatterns = [
    # To'lov - User bu URL'ga o'tsa Payme'ga redirect bo'ladi
    # GET /api/payme/pay/<tariff_id>/
    path('pay/<int:tariff_id>/', PaymePayView.as_view(), name='pay'),
    
    # Webhook - Payme serveri chaqiradi
    # POST /api/payme/webhook/
    path('webhook/', PaymeWebhookAPIView.as_view(), name='webhook'),
]

