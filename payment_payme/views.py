# ============================================
# payment_payme/views.py - KOMPYUTER VA TELEFON UCHUN
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated,AllowAny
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
    """
    Foydalanuvchi mobil qurilmadan kirganini aniqlash
    """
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
    
    📱 TELEFON: Payme ilovasiga o'tadi (agar ilova o'rnatilgan bo'lsa)
    💻 KOMPYUTER: Payme web sahifasiga (checkout.paycom.uz) o'tadi
    """
    permission_classes = [AllowAny]
    
    def get(self, request, tariff_id):
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        # ============================================
        # 1. ORDER YARATISH
        # ============================================
        order = PaymentTransaction.objects.create(
            user=request.user,
            tariff=tariff,
            amount=int(tariff.price * 100),  # Tiyinda
            provider='payme',
            status='pending'
        )
        
        logger.info(f"[PAYME] Order yaratildi: ID={order.id}, User={request.user.id}, Tariff={tariff.id}")
        
        # ============================================
        # 2. PAYMENT URL YARATISH
        # ============================================
        try:
            site_url = getattr(settings, 'SITE_URL', 'https://xanna.uz')
            return_url = f"{site_url}/payment/success/"
            
            # Payme kutubxonasi orqali URL yaratish
            payment_url = payme.initializer.generate_pay_link(
                id=order.id,
                amount=int(tariff.price),  # So'mda
                return_url=return_url
            )
            
            # ============================================
            # 3. MOBIL YOKI KOMPYUTER?
            # ============================================
            if is_mobile(request):
                # 📱 TELEFON - Payme ilovasiga yo'naltirish
                logger.info(f"[PAYME] 📱 Mobil qurilma")
            else:
                # 💻 KOMPYUTER - checkout.paycom.uz sahifasiga yo'naltirish
                logger.info(f"[PAYME] 💻 Kompyuter")
            
            logger.info(f"[PAYME] Payment URL: {payment_url}")
            
            # ============================================
            # 4. REDIRECT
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


class PaymeWebhookAPIView(PaymeWebHookAPIView):
    """
    PAYME WEBHOOK
    
    POST /api/payme/webhook/
    
    Bu URL'ni Payme merchant kabinetiga berasiz:
    https://xanna.uz/api/payme/webhook/
    """
    
    def successfully_payment(self, params, transaction):
        """✅ TO'LOV MUVAFFAQIYATLI"""
        logger.info(f"[PAYME WEBHOOK] ✅ To'lov keldi: {transaction.transaction_id}")
        
        try:
            # Bizning order'ni topish
            order = PaymentTransaction.objects.get(
                id=transaction.account_id,
                provider='payme'
            )
            logger.info(f"[PAYME] Order topildi: ID={order.id}, User={order.user_id}")
        except PaymentTransaction.DoesNotExist:
            logger.error(f"[PAYME ERROR] Order topilmadi: {transaction.account_id}")
            return
        
        # Qayta ishlamaslik
        if order.status == 'paid':
            logger.warning(f"[PAYME] Order allaqachon paid: {order.id}")
            return
        
        # Order'ni PAID qilish
        order.status = 'paid'
        order.provider_invoice_id = str(transaction.transaction_id)
        order.save(update_fields=['status', 'provider_invoice_id'])
        logger.info(f"[PAYME] ✅ Order PAID: {order.id}")
        
        # Obunani aktivlashtirish
        self._activate_subscription(order.user, order.tariff)
    
    def cancelled_payment(self, params, transaction):
        """❌ TO'LOV BEKOR QILINDI"""
        logger.info(f"[PAYME WEBHOOK] ❌ To'lov bekor: {transaction.transaction_id}")
        
        try:
            order = PaymentTransaction.objects.get(
                id=transaction.account_id,
                provider='payme'
            )
            order.status = 'cancelled'
            order.save(update_fields=['status'])
            logger.info(f"[PAYME] Order cancelled: {order.id}")
        except Exception as e:
            logger.error(f"[PAYME ERROR] Bekor qilishda xato: {e}")
    
    def _activate_subscription(self, user, tariff):
        """
        💳 OBUNANI AKTIVLASHTIRISH
        
        - Aktiv obuna bor → uzaytirish
        - Aktiv obuna yo'q → yangi yaratish
        """
        now = timezone.now()
        
        logger.info(f"[SUBSCRIPTION] User={user.id}, Tariff={tariff.name}, Days={tariff.duration_days}")
        
        # Aktiv obuna bormi?
        active_sub = ClientTariff.objects.filter(
            user=user,
            status='active',
            expires_at__gt=now
        ).first()
        
        if active_sub:
            # ➕ UZAYTIRISH
            old_expires = active_sub.expires_at
            new_expires = old_expires + tariff.get_duration_timedelta()
            
            active_sub.expires_at = new_expires
            active_sub.save(update_fields=['expires_at'])
            
            logger.info(f"[SUBSCRIPTION] ✅ UZAYTIRILDI: {old_expires.date()} → {new_expires.date()}")
        else:
            # 🆕 YANGI OBUNA
            # Eski obunalarni expired qilish
            ClientTariff.objects.filter(
                user=user,
                status='active'
            ).update(status='expired')
            
            # Yangi obuna yaratish
            new_expires = now + tariff.get_duration_timedelta()
            
            ClientTariff.objects.create(
                user=user,
                tariff=tariff,
                status='active',
                expires_at=new_expires
            )
            
            logger.info(f"[SUBSCRIPTION] ✅ YANGI OBUNA: expires={new_expires.date()}, days={tariff.duration_days}")