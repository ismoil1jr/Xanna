# ============================================
# payment_click/views.py - CLICK_UP KUTUBXONASI BILAN
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404, redirect
from django.conf import settings
from django.utils import timezone
import logging

from click_up import ClickUp
from click_up.views import ClickWebhook
from click_up.models import ClickTransaction

from payment.models import PaymentTransaction
from tariffs.models import Tariff, ClientTariff

logger = logging.getLogger('payment_click')

# Click instance
click_up = ClickUp(
    service_id=settings.CLICK_SERVICE_ID,
    merchant_id=settings.CLICK_MERCHANT_ID
)


class ClickPayView(APIView):
    """
    CLICK ORQALI TO'LOV
    
    GET /api/click/pay/<tariff_id>/
    
    User bu URL'ga o'tganda:
    1. Order yaratiladi
    2. Click ilovasiga redirect bo'ladi
    3. User to'laydi
    4. Webhook keladi
    5. Obuna aktivlashadi
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, tariff_id):
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        # 1. ORDER YARATISH
        order = PaymentTransaction.objects.create(
            user=request.user,
            tariff=tariff,
            amount=int(tariff.price * 100),  # Tiyin da
            provider='click',
            status='pending'
        )
        
        logger.info(f"[CLICK] Order: ID={order.id}, User={request.user.id}, Tariff={tariff.id}")
        
        # 2. CLICK LINK YARATISH (kutubxona orqali)
        try:
            site_url = getattr(settings, 'SITE_URL', 'https://xanna.uz')
            
            payment_url = click_up.initializer.generate_pay_link(
                id=order.id,
                amount=int(tariff.price),  # So'mda
                return_url=f"{site_url}/payment/success/"
            )
            
            logger.info(f"[CLICK] Payment URL: {payment_url}")
            
            # 3. CLICK ILOVASIGA REDIRECT
            return redirect(payment_url)
            
        except Exception as e:
            logger.error(f"[CLICK ERROR] {e}")
            order.status = 'failed'
            order.save(update_fields=['status'])
            
            return Response({
                'success': False,
                'error': str(e)
            }, status=500)


class ClickWebhookAPIView(ClickWebhook):
    """
    CLICK WEBHOOK
    
    POST /api/click/webhook/
    
    Bu URL'ni Click merchant kabinetiga berasiz.
    """
    
    def successfully_payment(self, params):
        """TO'LOV MUVAFFAQIYATLI"""
        logger.info(f"[CLICK WEBHOOK] To'lov: {params.click_trans_id}")
        
        try:
            click_tx = ClickTransaction.objects.get(
                transaction_id=params.click_trans_id
            )
        except ClickTransaction.DoesNotExist:
            logger.error("[ERROR] ClickTransaction topilmadi")
            return
        
        try:
            order = PaymentTransaction.objects.get(
                id=click_tx.account_id,
                provider='click'
            )
            logger.info(f"[OK] Order: ID={order.id}, User={order.user_id}, Tariff={order.tariff_id}")
        except PaymentTransaction.DoesNotExist:
            logger.error("[ERROR] Order topilmadi")
            return
        
        if order.status == 'paid':
            logger.warning("[SKIP] Allaqachon paid")
            return
        
        order.status = 'paid'
        order.provider_invoice_id = str(click_tx.transaction_id)
        order.save(update_fields=['status', 'provider_invoice_id'])
        logger.info(f"[OK] Order PAID: {order.id}")
        
        self._activate_subscription(order.user, order.tariff)
    
    def cancelled_payment(self, params):
        """TO'LOV BEKOR QILINDI"""
        logger.info(f"[CLICK WEBHOOK] Bekor qilindi")
        try:
            click_tx = ClickTransaction.objects.get(
                transaction_id=params.click_trans_id
            )
            order = PaymentTransaction.objects.get(
                id=click_tx.account_id,
                provider='click'
            )
            order.status = 'cancelled'
            order.save(update_fields=['status'])
        except:
            pass
    
    def _activate_subscription(self, user, tariff):
        """OBUNANI AKTIVLASHTIRISH"""
        now = timezone.now()
        
        active_sub = ClientTariff.objects.filter(
            user=user,
            status='active',
            expires_at__gt=now
        ).first()
        
        if active_sub:
            # UZAYTIRISH
            new_expires = active_sub.expires_at + tariff.get_duration_timedelta()
            active_sub.expires_at = new_expires
            active_sub.save(update_fields=['expires_at'])
            logger.info(f"[OK] UZAYTIRILDI: {new_expires}")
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
            logger.info(f"[OK] YANGI OBUNA: {new_expires} ({tariff.duration_days} kun)")