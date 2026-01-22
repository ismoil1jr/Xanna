# ============================================
# 4. shop/views.py - TO'LOV YARATISH
# ============================================
from django.shortcuts import redirect
from django.conf import settings
from payment.models import PaymentTransaction
import base64
# ============================================
# 3. shop/views.py - SOTIB OLISH SAHIFASI
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from tariffs.models import Tariff


class TariffPurchasePageView(APIView):
    """
    SOTIB OLISH SAHIFASI
    URL: /api/tariff/{id}/purchase
    
    Bu yerda:
    - Tarif haqida ma'lumot
    - Click va Payme tugmalari
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, tariff_id):
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        return Response({
            'success': True,
            'user': {
                'id': request.user.id,
                'name': request.user.get_full_name() if hasattr(request.user, 'get_full_name') else request.user.phone_number
            },
            'tariff': {
                'id': tariff.id,
                'name': tariff.name,
                'price': float(tariff.price),
                'price_formatted': f"{tariff.price:,.0f} so'm",
                'duration_days': tariff.duration_days,
                'duration_text': self._get_duration_text(tariff.duration_days),
                'features': [
                    "✅ Cheksiz chat",
                    "✅ Barcha kategoriyalar",
                    f"✅ {tariff.duration_days} kun foydalanish",
                ]
            },
            'payment_providers': [
                {
                    'id': 'click',
                    'name': 'Click',
                    'icon': '💳',
                    'description': 'Bank kartasi orqali',
                    'action_url': f'/api/payment/pay/{tariff.id}/click'
                },
                {
                    'id': 'payme',
                    'name': 'Payme',
                    'icon': '💰',
                    'description': 'Payme orqali',
                    'action_url': f'/api/payment/pay/{tariff.id}/payme'
                }
            ]
        })
    
    def _get_duration_text(self, days):
        if days == 1:
            return "1 kun"
        elif days == 7:
            return "1 hafta"
        elif days == 30:
            return "1 oy"
        elif days == 90:
            return "3 oy"
        elif days == 365:
            return "1 yil"
        else:
            return f"{days} kun"


class PaymentRedirectView(APIView):
    """
    TO'LOV YARATISH VA CLICK/PAYME GA YO'NALTIRISH
    URL: /api/payment/pay/{tariff_id}/{provider}
    
    Bu view:
    1. Order yaratadi (PaymentTransaction)
    2. Click/Payme linkini yaratadi
    3. TO'G'RIDAN-TO'G'RI redirect qiladi
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, tariff_id, provider):
        # Validatsiya
        if provider not in ['click', 'payme']:
            return Response({
                'error': 'Faqat click yoki payme'
            }, status=400)
        
        # Tarifni topish
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        # ✅ ORDER YARATISH (PaymentTransaction)
        amount_tiyin = int(tariff.price * 100)
        
        order = PaymentTransaction.objects.create(
            user=request.user,  # ✅ User ID saqlanadi
            tariff=tariff,      # ✅ Tarif ID saqlanadi
            amount=amount_tiyin,
            provider=provider,  # ✅ click yoki payme
            status='pending'
        )
        
        # ✅ TO'LOV LINKINI YARATISH
        if provider == 'click':
            payment_url = self._create_click_url(order, tariff)
        else:
            payment_url = self._create_payme_url(order, tariff)
        
        # ✅ TO'G'RIDAN-TO'G'RI CLICK/PAYME GA YO'NALTIRISH
        return redirect(payment_url)
    
    def _create_click_url(self, order, tariff):
        """Click ilovasiga link"""
        from click_up import ClickUp
        
        click_up = ClickUp(
            service_id=settings.CLICK_SERVICE_ID,
            merchant_id=settings.CLICK_MERCHANT_ID
        )
        
        # Click linkini yaratish
        # Bu link Click ilovasini ochadi
        return click_up.initializer.generate_pay_link(
            id=order.id,  # ✅ Order ID
            amount=tariff.price,  # ✅ Narx (so'mda)
            return_url=f"{settings.SITE_URL}/payment/success"
        )
    
    def _create_payme_url(self, order, tariff):
        """Payme ilovasiga link"""
        merchant_id = settings.PAYME_ID
        amount_tiyin = int(tariff.price * 100)
        
        # Payme parametrlari
        params = f"m={merchant_id};ac.id={order.id};a={amount_tiyin}"
        encoded = base64.b64encode(params.encode()).decode()
        
        # Payme linkini yaratish
        return f"https://checkout.paycom.uz/{encoded}"
