# payment/urls.py - SHU HOLDA QOLADI
from django.urls import path
from .views import PaymePayView, PaymeWebhookView

app_name = 'payment'

urlpatterns = [
    path('pay/<int:tariff_id>/', PaymePayView.as_view(), name='pay'),
    path('webhook/', PaymeWebhookView.as_view(), name='webhook'),
]