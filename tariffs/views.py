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
    """
    TARIFLAR RO'YXATI
    
    GET /tariffs/list/
    """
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


class TariffPurchaseAPIView(APIView):
    """
    SOTIB OLISH SAHIFASI
    
    GET /tariffs/<id>/purchase/
    
    User bu sahifada:
    1. Tarif ma'lumotlarini ko'radi
    2. Click yoki Payme tanlaydi
    3. Tanlagan provayderga o'tadi (redirect)
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, tariff_id):
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        return Response({
            'success': True,
            'message': "To'lov usulini tanlang",
            
            'user': {
                'id': request.user.id,
                'phone': getattr(request.user, 'phone_number', None),
                'name': request.user.get_full_name() if hasattr(request.user, 'get_full_name') else str(request.user),
            },
            
            'tariff': {
                'id': tariff.id,
                'name': tariff.name,
                'price': float(tariff.price),
                'price_formatted': f"{tariff.price:,.0f} so'm",
                'duration_days': tariff.duration_days,
                'duration_text': self._get_duration_text(tariff.duration_days),
            },
            
            # TO'LOV PROVIDERLARI
            # User birini tanlasa, o'sha URL'ga o'tadi
            # URL'ga o'tganda order yaratiladi va ilovaga redirect bo'ladi
            'payment_providers': {
                'click': {
                    'name': 'Click',
                    'url': f'/api/click/pay/{tariff.id}/',
                    'method': 'GET'
                },
                'payme': {
                    'name': 'Payme',
                    'url': f'/api/payme/pay/{tariff.id}/',
                    'method': 'GET'
                }
            }
        })
    
    def _get_duration_text(self, days):
        texts = {1: "1 kun", 7: "1 hafta", 30: "1 oy", 90: "3 oy", 365: "1 yil"}
        return texts.get(days, f"{days} kun")


class MySubscriptionView(APIView):
    """
    MENING OBUNALARIM
    
    GET /tariffs/my-subscription/
    """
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