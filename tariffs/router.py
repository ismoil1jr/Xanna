# ============================================
# tariffs/urls.py
# ============================================
from django.urls import path
from .views import (
    TariffListAPIView,
    TariffPurchaseAPIView,
    MySubscriptionView,
)

app_name = 'tariffs'

urlpatterns = [
    # Tariflar ro'yxati
    # GET /tariffs/list/
    path('list/', TariffListAPIView.as_view(), name='tariff-list'),
    
    # Sotib olish sahifasi
    # GET /tariffs/<id>/purchase/
    path('<int:tariff_id>/purchase/', TariffPurchaseAPIView.as_view(), name='tariff-purchase'),
    
    # Mening obunalarim
    # GET /tariffs/my-subscription/
    path('my-subscription/', MySubscriptionView.as_view(), name='my-subscription'),
]