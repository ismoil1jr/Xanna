# ============================================
# payment_payme/urls.py
# ============================================
from django.urls import path
from .views import PaymePayView, PaymeWebhookAPIView

app_name = 'payment_payme'

urlpatterns = [
    # To'lov
    path('pay/<int:tariff_id>/', PaymePayView.as_view(), name='pay'),
    
    # Webhook
    path('webhook/', PaymeWebhookAPIView.as_view(), name='webhook'),
]