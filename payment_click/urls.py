# ============================================
# payment_click/urls.py
# ============================================
from django.urls import path
from .views import ClickPayView, ClickWebhookAPIView

app_name = 'payment_click'

urlpatterns = [
    # To'lov - User bu URL'ga o'tsa Click'ga redirect bo'ladi
    # GET /api/click/pay/<tariff_id>/
    path('pay/<int:tariff_id>/', ClickPayView.as_view(), name='pay'),
    
    # Webhook - Click serveri chaqiradi
    # POST /api/click/webhook/
    path('webhook/', ClickWebhookAPIView.as_view(), name='webhook'),
]