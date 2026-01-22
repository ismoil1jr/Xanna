from django.urls import path
from .views import TariffPurchasePageView, PaymentRedirectView

urlpatterns = [
    path('tariff/<int:tariff_id>/purchase/', TariffPurchasePageView.as_view()),
    path('payment/pay/<int:tariff_id>/<str:provider>/', PaymentRedirectView.as_view()),
]