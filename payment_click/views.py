# ============================================
# payment_click/views.py - CLICK TO'LOV TIZIMI
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404, redirect
from django.conf import settings
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from datetime import timedelta

from click_up import ClickUp
from click_up.views import ClickWebhook

from payment.models import PaymentTransaction
from tariffs.models import Tariff, ClientTariff

# Click instance
click_up = ClickUp(
    service_id=settings.CLICK_SERVICE_ID,
    merchant_id=settings.CLICK_MERCHANT_ID
)


def is_mobile(request):
    user_agent = request.META.get('HTTP_USER_AGENT', '').lower()
    mobile_keywords = ['android', 'iphone', 'ipad', 'mobile', 'phone']
    return any(kw in user_agent for kw in mobile_keywords)


class ClickPayView(APIView):
    """
    CLICK ORQALI TO'LOV
    GET /api/click/pay/<tariff_id>/
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, tariff_id):
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        # ORDER YARATISH (so'mda)
        order = PaymentTransaction.objects.create(
            user=request.user,
            tariff=tariff,
            amount=int(tariff.price),  # So'mda
            provider='click',
            status='pending'
        )
        
        print(f"[CLICK] Order: ID={order.order_id}, User={request.user.id}, Amount={order.amount} so'm")
        
        try:
            site_url = getattr(settings, 'SITE_URL', 'https://xannaofficial.uz')
            return_url = f"{site_url}"
            
            payment_url = click_up.initializer.generate_pay_link(
                id=order.order_id,
                amount=int(tariff.price),
                return_url=return_url
            )
            
            device = "📱 Mobil" if is_mobile(request) else "💻 Kompyuter"
            print(f"[CLICK] {device} - Redirect: {payment_url}")
            
            return redirect(payment_url)
            
        except Exception as e:
            print(f"[CLICK ERROR] {e}")
            order.status = 'failed'
            order.save(update_fields=['status'])
            
            return Response({'success': False, 'error': str(e)}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class ClickWebhookAPIView(ClickWebhook):
    """
    CLICK WEBHOOK
    POST /api/click/webhook/
    """
    
    def successfully_payment(self, params):
        """TO'LOV MUVAFFAQIYATLI"""
        print(f"[CLICK WEBHOOK] ========== TO'LOV KELDI ==========")
        print(f"[CLICK] click_trans_id: {params.click_trans_id}")
        print(f"[CLICK] merchant_trans_id (order_id): {params.merchant_trans_id}")
        print(f"[CLICK] amount: {params.amount}")
        
        try:
            order_id = params.merchant_trans_id
            
            order = PaymentTransaction.objects.get(order_id=order_id, provider='click')
            print(f"[CLICK] Order topildi: ID={order.order_id}, Status={order.status}")
            
            if order.status == 'paid':
                print(f"[CLICK] Allaqachon paid!")
                return
            
            order.status = 'paid'
            order.provider_invoice_id = str(params.click_trans_id)
            order.save(update_fields=['status', 'provider_invoice_id', 'updated_at'])
            print(f"[CLICK] Order PAID bo'ldi!")
            
            self._activate_subscription(order.user, order.tariff)
            print(f"[CLICK] Obuna aktivlashtirildi!")
            
        except PaymentTransaction.DoesNotExist:
            print(f"[CLICK ERROR] Order topilmadi: {params.merchant_trans_id}")
        except Exception as e:
            print(f"[CLICK ERROR] {e}")
    
    def cancelled_payment(self, params):
        """TO'LOV BEKOR QILINDI"""
        print(f"[CLICK] To'lov bekor: {params.click_trans_id}")
        
        try:
            order = PaymentTransaction.objects.get(
                order_id=params.merchant_trans_id,
                provider='click'
            )
            order.status = 'cancelled'
            order.save(update_fields=['status', 'updated_at'])
            print(f"[CLICK] Order cancelled: {order.order_id}")
        except Exception as e:
            print(f"[CLICK ERROR] {e}")
    
    def _activate_subscription(self, user, tariff):
        """OBUNANI AKTIVLASHTIRISH"""
        now = timezone.now()
        
        print(f"[SUBSCRIPTION] User={user.id}, Tariff={tariff.name}, Days={tariff.duration_days}")
        
        active_sub = ClientTariff.objects.filter(
            user=user,
            status='active',
            expires_at__gt=now
        ).first()
        
        if active_sub:
            new_expires = active_sub.expires_at + timedelta(days=tariff.duration_days)
            active_sub.expires_at = new_expires
            active_sub.save(update_fields=['expires_at', 'updated_at'])
            print(f"[SUBSCRIPTION] UZAYTIRILDI: +{tariff.duration_days} kun")
        else:
            ClientTariff.objects.filter(user=user, status='active').update(status='expired')
            new_expires = now + timedelta(days=tariff.duration_days)
            ClientTariff.objects.create(
                user=user,
                tariff=tariff,
                status='active',
                expires_at=new_expires
            )
            print(f"[SUBSCRIPTION] YANGI OBUNA: {tariff.duration_days} kun")