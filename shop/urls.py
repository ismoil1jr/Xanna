from django.urls import path

from shop.views import OrderCreate

urlpatterns = [
    path("order/create/", OrderCreate.as_view(), name="order-create"),
]
