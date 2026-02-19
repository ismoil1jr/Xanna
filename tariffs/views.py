# ============================================
# tariffs/views.py
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Tariff, ClientTariff
from .serializers import TariffListSerializer, MySubscriptionSerializer
from .utils import get_active_subscription


class TariffListAPIView(APIView):
    """TARIFLAR RO'YXATI"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        tariffs = Tariff.objects.filter(is_active=True).order_by('price')
        serializer = TariffListSerializer(tariffs, many=True)
        
        active_sub = get_active_subscription(request.user)
        
        return Response({
            'success': True,
            'user': {
                'id': request.user.id,
                'phone': getattr(request.user, 'phone_number', None),
                'name': request.user.get_full_name() if hasattr(request.user, 'get_full_name') else str(request.user),
                'has_subscription': active_sub is not None,
            },
            'tariffs': serializer.data
        })


class TariffPurchaseView(APIView):
    """PROVIDER TANLASH SAHIFASI"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request, tariff_id):
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        return Response({
            "success": True,
            
            # Tarif
            "tariff": {
                "id": tariff.id,
                "name": tariff.name,
                "price": int(tariff.price * 100),  # ✅ So'mda (47000)
                "price_formatted": f"{int(tariff.price * 100):,} so'm".replace(',', ' '),  # ✅ "47 000 so'm"
                "duration_days": tariff.duration_days,
                "duration_text": f"{tariff.duration_days} kun"
            },
            
            # To'lov provaiderlari
            "payment_providers": [
                {
                    "name": "Click",
                    "logo": "https://click.uz/click/images/logo.svg",
                    "payment_url": f"/api/click/pay/{tariff.id}/",
                    "description": "Click orqali to'lash"
                },
                {
                    "name": "Payme",    
                    "logo": "https://payme.uz/logo.png",
                    "payment_url": f"/api/payme/pay/{tariff.id}/",
                    "description": "Payme orqali to'lash"
                }
            ]
        })


class MySubscriptionView(APIView):
    """MENING OBUNALARIM"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        subscription = get_active_subscription(request.user)
        
        if not subscription:
            return Response({
                'success': True,
                'has_subscription': False,
                'message': "Sizda aktiv obuna yo'q",
                'subscription': None
            })
        
        serializer = MySubscriptionSerializer(subscription)
        
        return Response({
            'success': True,
            'has_subscription': True,
            'subscription': serializer.data
        })