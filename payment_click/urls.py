# ============================================
# payment_click/urls.py
# ============================================
from django.urls import path
from .views import ClickPayView, ClickWebhookAPIView

app_name = 'payment_click'

urlpatterns = [
    path('pay/<int:tariff_id>/', ClickPayView.as_view(), name='pay'),
    path('webhook/', ClickWebhookAPIView.as_view(), name='webhook'),
]