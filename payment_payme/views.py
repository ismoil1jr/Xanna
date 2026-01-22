# ============================================
# payment_payme/views.py - PAYME KUTUBXONASI BILAN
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


class PaymePayView(APIView):
    """
    PAYME ORQALI TO'LOV
    
    GET /api/payme/pay/<tariff_id>/
    
    User bu URL'ga o'tganda:
    1. Order yaratiladi
    2. Payme ilovasiga redirect bo'ladi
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
            provider='payme',
            status='pending'
        )
        
        logger.info(f"[PAYME] Order: ID={order.id}, User={request.user.id}, Tariff={tariff.id}")
        
        # 2. PAYME LINK YARATISH (kutubxona orqali)
        try:
            site_url = getattr(settings, 'SITE_URL', 'https://xannaofficial.uz')
            
            payment_url = payme.initializer.generate_pay_link(
                id=order.id,
                amount=int(tariff.price),  # So'mda
                return_url=f"{site_url}/me"
            )
            
            logger.info(f"[PAYME] Payment URL: {payment_url}")
            
            # 3. PAYME ILOVASIGA REDIRECT
            return redirect(payment_url)
            
        except Exception as e:
            logger.error(f"[PAYME ERROR] {e}")
            order.status = 'failed'
            order.save(update_fields=['status'])
            
            return Response({
                'success': False,
                'error': str(e)
            }, status=500)


class PaymeWebhookAPIView(PaymeWebHookAPIView):
    """
    PAYME WEBHOOK
    
    POST /api/payme/webhook/
    
    Bu URL'ni Payme merchant kabinetiga berasiz.
    """
    
    def successfully_payment(self, params, transaction):
        """TO'LOV MUVAFFAQIYATLI"""
        logger.info(f"[PAYME WEBHOOK] To'lov: {transaction.transaction_id}")
        
        try:
            order = PaymentTransaction.objects.get(
                id=transaction.account_id,
                provider='payme'
            )
            logger.info(f"[OK] Order: ID={order.id}, User={order.user_id}, Tariff={order.tariff_id}")
        except PaymentTransaction.DoesNotExist:
            logger.error(f"[ERROR] Order topilmadi: {transaction.account_id}")
            return
        
        if order.status == 'paid':
            logger.warning("[SKIP] Allaqachon paid")
            return
        
        order.status = 'paid'
        order.provider_invoice_id = str(transaction.transaction_id)
        order.save(update_fields=['status', 'provider_invoice_id'])
        logger.info(f"[OK] Order PAID: {order.id}")
        
        self._activate_subscription(order.user, order.tariff)
    
    def cancelled_payment(self, params, transaction):
        """TO'LOV BEKOR QILINDI"""
        logger.info(f"[PAYME WEBHOOK] Bekor qilindi")
        try:
            order = PaymentTransaction.objects.get(
                id=transaction.account_id,
                provider='payme'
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