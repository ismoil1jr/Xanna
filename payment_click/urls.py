# ============================================
# payment_click/urls.py
# ============================================
from django.urls import path
from .views import ClickPayView, ClickWebhookAPIView

app_name = 'payment_click'

urlpatterns = [
    # To'lov
    path('pay/<int:tariff_id>/', ClickPayView.as_view(), name='pay'),
    
    # Webhook
    path('webhook/', ClickWebhookAPIView.as_view(), name='webhook'),
]