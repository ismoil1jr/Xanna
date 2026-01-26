# ============================================
# payment_payme/views.py - TO'G'RILANGAN
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404, redirect
from django.conf import settings
from django.utils import timezone
import logging

from payme import Payme
from payme.views import PaymeWebHookAPIView

from payment.models import PaymentTransaction
from tariffs.models import Tariff, ClientTariff

logger = logging.getLogger('payment_payme')

# Payme instance
payme = Payme(payme_id=settings.PAYME_ID)


def is_mobile(request):
    """Foydalanuvchi mobil qurilmadan kirganini aniqlash"""
    user_agent = request.META.get('HTTP_USER_AGENT', '').lower()
    
    mobile_keywords = [
        'android', 'iphone', 'ipad', 'ipod', 'mobile', 
        'phone', 'tablet', 'opera mini', 'opera mobi'
    ]
    
    for keyword in mobile_keywords:
        if keyword in user_agent:
            return True
    
    return False


class PaymePayView(APIView):
    """
    PAYME ORQALI TO'LOV
    
    GET /api/payme/pay/<tariff_id>/
    
    ⚠️ User login qilgan bo'lishi SHART!
    Chunki qaysi user to'laganini bilishimiz kerak.
    """
    permission_classes = [IsAuthenticated]  # ✅ User login bo'lishi SHART
    
    def get(self, request, tariff_id):
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        # ============================================
        # 1. ORDER YARATISH
        # ============================================
        order = PaymentTransaction.objects.create(
            user=request.user,  # ✅ Login qilgan user
            tariff=tariff,
            amount=int(tariff.price * 100),  # Tiyinda
            provider='payme',
            status='pending'
        )
        
        logger.info(f"[PAYME] Order: ID={order.id}, User={request.user.id}, Tariff={tariff.id}, Amount={tariff.price}")
        
        # ============================================
        # 2. PAYMENT URL YARATISH
        # ============================================
        try:
            site_url = getattr(settings, 'SITE_URL', 'https://xannaofficial.uz')
            return_url = f"{site_url}/payment/success/"
            
            # Payme URL yaratish
            payment_url = payme.initializer.generate_pay_link(
                id=order.id,
                amount=int(tariff.price),  # So'mda
                return_url=return_url
            )
            
            # Log
            device = "📱 Mobil" if is_mobile(request) else "💻 Kompyuter"
            logger.info(f"[PAYME] {device} - Redirect: {payment_url}")
            
            # ============================================
            # 3. PAYME SAHIFASIGA REDIRECT
            # ============================================
            return redirect(payment_url)
            
        except Exception as e:
            logger.error(f"[PAYME ERROR] {e}")
            order.status = 'failed'
            order.save(update_fields=['status'])
            
            return Response({
                'success': False,
                'error': f"To'lov tizimida xatolik: {str(e)}"
            }, status=500)

from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

@method_decorator(csrf_exempt, name='dispatch')
class PaymeWebhookAPIView(PaymeWebHookAPIView):
    """
    PAYME WEBHOOK
    
    POST /api/payme/webhook/
    
    Payme serveri bu URL'ga to'lov natijasini yuboradi.
    Webhook URL: https://xannaofficial.uz/api/payme/webhook/
    """
    
    def successfully_payment(self, params, transaction):
        """✅ TO'LOV MUVAFFAQIYATLI"""
        logger.info(f"[PAYME WEBHOOK] To'lov keldi: {transaction.transaction_id}")
        
        try:
            order = PaymentTransaction.objects.get(
                id=transaction.account_id,
                provider='payme'
            )
            logger.info(f"[PAYME] Order topildi: ID={order.id}, User={order.user_id}")
        except PaymentTransaction.DoesNotExist:
            logger.error(f"[PAYME ERROR] Order topilmadi: {transaction.account_id}")
            return
        
        if order.status == 'paid':
            logger.warning(f"[PAYME] Allaqachon paid: {order.id}")
            return
        
        # PAID qilish
        order.status = 'paid'
        order.provider_invoice_id = str(transaction.transaction_id)
        order.save(update_fields=['status', 'provider_invoice_id'])
        logger.info(f"[PAYME] ✅ Order PAID: {order.id}")
        
        # Obuna aktivlashtirish
        self._activate_subscription(order.user, order.tariff)
    
    def cancelled_payment(self, params, transaction):
        """❌ TO'LOV BEKOR QILINDI"""
        logger.info(f"[PAYME WEBHOOK] Bekor: {transaction.transaction_id}")
        
        try:
            order = PaymentTransaction.objects.get(
                id=transaction.account_id,
                provider='payme'
            )
            order.status = 'cancelled'
            order.save(update_fields=['status'])
            logger.info(f"[PAYME] Order cancelled: {order.id}")
        except Exception as e:
            logger.error(f"[PAYME ERROR] {e}")
    
    def _activate_subscription(self, user, tariff):
        """💳 OBUNANI AKTIVLASHTIRISH"""
        now = timezone.now()
        
        logger.info(f"[SUBSCRIPTION] User={user.id}, Tariff={tariff.name}, Days={tariff.duration_days}")
        
        active_sub = ClientTariff.objects.filter(
            user=user,
            status='active',
            expires_at__gt=now
        ).first()
        
        if active_sub:
            # UZAYTIRISH
            old_expires = active_sub.expires_at
            new_expires = old_expires + tariff.get_duration_timedelta()
            active_sub.expires_at = new_expires
            active_sub.save(update_fields=['expires_at'])
            logger.info(f"[SUBSCRIPTION] ✅ UZAYTIRILDI: +{tariff.duration_days} kun")
        else:
            # YANGI OBUNA
            ClientTariff.objects.filter(user=user, status='active').update(status='expired')
            new_expires = now + tariff.get_duration_timedelta()
            ClientTariff.objects.create(
                user=user,
                tariff=tariff,
                status='active',
                expires_at=new_expires
            )
            logger.info(f"[SUBSCRIPTION] ✅ YANGI OBUNA: {tariff.duration_days} kun")