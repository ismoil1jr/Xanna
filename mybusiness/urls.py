from django.urls import path
from .views import MyBusinessView

urlpatterns = [
    path('business/', MyBusinessView.as_view(), name='mybusiness'),
]