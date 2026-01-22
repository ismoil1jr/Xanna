# ============================================
# 3. shop/views.py - ORDER CREATE
# ============================================
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone

from tariffs.models import Tariff
from tariffs.utils import get_active_subscription
from payment.models import PaymentTransaction
from click_up import ClickUp
from django.conf import settings


click_up = ClickUp(
    service_id=settings.CLICK_SERVICE_ID,
    merchant_id=settings.CLICK_MERCHANT_ID
)


class OrderCreateAPIView(APIView):
    """
    ORDER YARATISH VA TO'LOV TIZIMIGA YO'NALTIRISH
    
    User "Sotib olish" bosadi:
    1. Tarif ID va to'lov usulini yuboradi
    2. Order yaratiladi (PaymentTransaction)
    3. To'lov linkiga yo'naltiriladi (Click/Payme/Paynet)
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        tariff_id = request.data.get('tariff_id')
        payment_method = request.data.get('payment_method')
        
        # ✅ VALIDATSIYA
        if not tariff_id:
            return Response({
                'error': 'tariff_id majburiy'
            }, status=400)
        
        if not payment_method:
            return Response({
                'error': 'payment_method majburiy (click/payme/paynet)'
            }, status=400)
        
        if payment_method not in ['click', 'payme', 'paynet']:
            return Response({
                'error': 'Noto\'g\'ri to\'lov usuli. Faqat: click, payme, paynet'
            }, status=400)
        
        # ✅ TARIFNI TOPISH
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        # ✅ HOZIRGI OBUNA HOLATINI TEKSHIRISH
        active_subscription = get_active_subscription(request.user)
        
        if active_subscription:
            days_remaining = (active_subscription.expires_at - timezone.now()).days
            new_expires = active_subscription.expires_at + tariff.get_duration_timedelta()
            
            subscription_info = {
                'action': 'extend',
                'current_tariff': active_subscription.tariff.name,
                'current_expires': active_subscription.expires_at,
                'days_remaining': max(days_remaining, 0),
                'after_payment_expires': new_expires,
                'total_days_after': (new_expires - timezone.now()).days
            }
        else:
            new_expires = timezone.now() + tariff.get_duration_timedelta()
            subscription_info = {
                'action': 'new',
                'after_payment_expires': new_expires,
                'days': tariff.duration_days
            }
        
        # ✅ ORDER YARATISH (PaymentTransaction)
        amount_tiyin = int(tariff.price * 100)  # Tiyin da
        
        order = PaymentTransaction.objects.create(
            user=request.user,
            tariff=tariff,
            amount=amount_tiyin,
            provider=payment_method,
            status='pending'
        )
        
        # ✅ TO'LOV LINKINI YARATISH
        payment_link = None
        
        try:
            if payment_method == 'click':
                # CLICK
                payment_link = click_up.initializer.generate_pay_link(
                    id=order.id,  # ✅ Order ID (Click bu ID ni webhook da qaytaradi)
                    amount=tariff.price,  # ✅ Narx (so'mda)
                    return_url="https://xannaofficial.uz/me"
                )
            
            elif payment_method == 'payme':
                # PAYME (keyinroq qo'shamiz)
                payment_link = "https://payme.uz/..."  # Placeholder
            
            elif payment_method == 'paynet':
                # PAYNET (keyinroq qo'shamiz)
                payment_link = "https://paynet.uz/..."  # Placeholder
        
        except Exception as e:
            return Response({
                'error': f'To\'lov linki yaratishda xatolik: {str(e)}'
            }, status=500)
        
        # ✅ JAVOB
        return Response({
            'success': True,
            'order': {
                'id': order.id,
                'status': 'pending',
                'created_at': order.created_at
            },
            'user': {
                'id': request.user.id,
                'phone': request.user.phone_number,
                'name': request.user.get_full_name() if hasattr(request.user, 'get_full_name') else request.user.phone_number
            },
            'tariff': {
                'id': tariff.id,
                'name': tariff.name,
                'price': float(tariff.price),
                'price_formatted': f"{tariff.price:,.0f} so'm",
                'duration_days': tariff.duration_days
            },
            'payment': {
                'method': payment_method,
                'link': payment_link,
            },
            'subscription_info': subscription_info
        })
    
    # def _get_instructions(self, method):
    #     """To'lov yo'riqnomalari"""
    #     instructions = {
    #         'click': [
    #             '1. "To\'lovga o\'tish" tugmasini bosing',
    #             '2. Click sahifasida karta ma\'lumotlarini kiriting',
    #             '3. SMS kodini kiriting va tasdiqlang',
    #             '4. To\'lov muvaffaqiyatli bo\'lsa, obuna avtomatik aktivlashadi'
    #         ],
    #         'payme': [
    #             '1. Payme ilovasini oching',
    #             '2. QR kodni skanerlang yoki raqamni kiriting',
    #             '3. To\'lovni tasdiqlang',
    #             '4. Obuna avtomatik aktivlashadi'
    #         ],
    #         'paynet': [
    #             '1. Paynet terminaliga boring',
    #             '2. "Xanna AI" ni tanlang',
    #             '3. Telefon raqamingizni kiriting',
    #             '4. To\'lovni amalga oshiring'
    #         ]
    #     }
        return instructions.get(method, [])
