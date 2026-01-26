# ============================================
# payment_click/views.py - KOMPYUTER VA TELEFON UCHUN
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404, redirect
from django.conf import settings
from django.utils import timezone
import logging
import re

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


class ClickPayView(APIView):
    """
    CLICK ORQALI TO'LOV
    
    GET /api/click/pay/<tariff_id>/
    
    📱 TELEFON: Click ilovasiga o'tadi (agar ilova o'rnatilgan bo'lsa)
    💻 KOMPYUTER: Click web sahifasiga o'tadi
    """
    # permission_classes = [IsAuthenticated]
    
    def get(self, request, tariff_id):
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        # ============================================
        # 1. ORDER YARATISH
        # ============================================
        order = PaymentTransaction.objects.create(
            user=request.user,
            tariff=tariff,
            amount=int(tariff.price * 100),  # Tiyinda
            provider='click',
            status='pending'
        )
        
        logger.info(f"[CLICK] Order yaratildi: ID={order.id}, User={request.user.id}, Tariff={tariff.id}")
        
        # ============================================
        # 2. PAYMENT URL YARATISH
        # ============================================
        try:
            site_url = getattr(settings, 'SITE_URL', 'https://xanna.uz')
            return_url = f"{site_url}/payment/success/"
            
            # Click kutubxonasi orqali URL yaratish
            payment_url = click_up.initializer.generate_pay_link(
                id=order.id,
                amount=int(tariff.price),  # So'mda
                return_url=return_url
            )
            
            # ============================================
            # 3. MOBIL YOKI KOMPYUTER?
            # ============================================
            if is_mobile(request):
                # 📱 TELEFON - Click ilovasiga yo'naltirish
                # Click universal link ishlatamiz
                # Bu avtomatik ilovani ochadi (agar o'rnatilgan bo'lsa)
                logger.info(f"[CLICK] 📱 Mobil qurilma - ilova URL: {payment_url}")
            else:
                # 💻 KOMPYUTER - Click web sahifasiga yo'naltirish
                logger.info(f"[CLICK] 💻 Kompyuter - web URL: {payment_url}")
            
            # ============================================
            # 4. REDIRECT
            # ============================================
            return redirect(payment_url)
            
        except Exception as e:
            logger.error(f"[CLICK ERROR] {e}")
            order.status = 'failed'
            order.save(update_fields=['status'])
            
            return Response({
                'success': False,
                'error': f"To'lov tizimida xatolik: {str(e)}"
            }, status=500)


class ClickWebhookAPIView(ClickWebhook):
    """
    CLICK WEBHOOK
    
    POST /api/click/webhook/
    
    Bu URL'ni Click merchant kabinetiga berasiz:
    https://xanna.uz/api/click/webhook/
    """
    
    def successfully_payment(self, params):
        """✅ TO'LOV MUVAFFAQIYATLI"""
        logger.info(f"[CLICK WEBHOOK] ✅ To'lov keldi: {params.click_trans_id}")
        
        try:
            # ClickTransaction topish
            click_tx = ClickTransaction.objects.get(
                transaction_id=params.click_trans_id
            )
            logger.info(f"[CLICK] ClickTransaction topildi: account_id={click_tx.account_id}")
        except ClickTransaction.DoesNotExist:
            logger.error(f"[CLICK ERROR] ClickTransaction topilmadi: {params.click_trans_id}")
            return
        
        try:
            # Bizning order'ni topish
            order = PaymentTransaction.objects.get(
                id=click_tx.account_id,
                provider='click'
            )
            logger.info(f"[CLICK] Order topildi: ID={order.id}, User={order.user_id}")
        except PaymentTransaction.DoesNotExist:
            logger.error(f"[CLICK ERROR] Order topilmadi: {click_tx.account_id}")
            return
        
        # Qayta ishlamaslik
        if order.status == 'paid':
            logger.warning(f"[CLICK] Order allaqachon paid: {order.id}")
            return
        
        # Order'ni PAID qilish
        order.status = 'paid'
        order.provider_invoice_id = str(click_tx.transaction_id)
        order.save(update_fields=['status', 'provider_invoice_id'])
        logger.info(f"[CLICK] ✅ Order PAID: {order.id}")
        
        # Obunani aktivlashtirish
        self._activate_subscription(order.user, order.tariff)
    
    def cancelled_payment(self, params):
        """❌ TO'LOV BEKOR QILINDI"""
        logger.info(f"[CLICK WEBHOOK] ❌ To'lov bekor: {params.click_trans_id}")
        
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
            logger.info(f"[CLICK] Order cancelled: {order.id}")
        except Exception as e:
            logger.error(f"[CLICK ERROR] Bekor qilishda xato: {e}")
    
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