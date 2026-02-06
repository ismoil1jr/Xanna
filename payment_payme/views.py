# ============================================
# payment/views.py - PAYME TO'LOV TIZIMI
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404, redirect
from django.conf import settings
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from datetime import timedelta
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
    mobile_keywords = ['android', 'iphone', 'ipad', 'mobile', 'phone']
    return any(kw in user_agent for kw in mobile_keywords)


# ============================================
# TO'LOV YARATISH VA PAYME'GA YO'NALTIRISH
# ============================================

class PaymePayView(APIView):
    """
    PAYME ORQALI TO'LOV
    
    GET /api/payme/pay/<tariff_id>/
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, tariff_id):
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        # ORDER YARATISH (tiyin da)
        order = PaymentTransaction.objects.create(
            user=request.user,
            tariff=tariff,
            amount=int(tariff.price * 100),  # 47000 * 100 = 4700000 tiyin
            provider='payme',
            status='pending'
        )
        
        logger.info(f"[PAYME] Order: ID={order.order_id}, User={request.user.id}, Tariff={tariff.id}, Amount={order.amount} tiyin")
        
        try:
            site_url = getattr(settings, 'SITE_URL', 'https://xannaofficial.uz')
            return_url = f"{site_url}"
            
            # YANGI:
            payment_url = payme.initializer.generate_pay_link(
                id=order.order_id,
                amount=int(tariff.price * 100),  # 4700000 (kutubxona yana *100 = 470000000)
                return_url=return_url
)
            
            device = "📱 Mobil" if is_mobile(request) else "💻 Kompyuter"
            logger.info(f"[PAYME] {device} - Redirect: {payment_url}")
            
            return redirect(payment_url)
            
        except Exception as e:
            logger.error(f"[PAYME ERROR] {e}")
            order.status = 'failed'
            order.save(update_fields=['status'])
            
            return Response({
                'success': False,
                'error': f"To'lov tizimida xatolik: {str(e)}"
            }, status=500)


# ============================================
# PAYME WEBHOOK
# ============================================

@method_decorator(csrf_exempt, name='dispatch')
class PaymeWebhookView(PaymeWebHookAPIView):
    """
    PAYME WEBHOOK
    """
    authentication_classes = []
    permission_classes = [AllowAny]
    
    def handle_successfully_payment(self, params, result, *args, **kwargs):
        """TO'LOV MUVAFFAQIYATLI"""
        print(f"[PAYME WEBHOOK] ========== TO'LOV KELDI ==========")
        print(f"[PAYME WEBHOOK] Params: {params}")
        print(f"[PAYME WEBHOOK] Result: {result}")
        
        try:
            from payme.models import PaymeTransactions
            
            trans_id = params.get('id') if isinstance(params, dict) else None
            print(f"[PAYME] Transaction ID: {trans_id}")
            
            order_id = None
            
            if trans_id:
                payme_trans = PaymeTransactions.objects.filter(transaction_id=trans_id).first()
                if payme_trans:
                    order_id = payme_trans.account_id
                    print(f"[PAYME] account_id (order_id): {order_id}")
            
            if not order_id:
                print(f"[PAYME ERROR] Order ID topilmadi!")
                return
            
            order = PaymentTransaction.objects.get(order_id=order_id, provider='payme')
            print(f"[PAYME] Order topildi: {order.order_id}, status={order.status}")
            
            if order.status == 'paid':
                print(f"[PAYME] Allaqachon paid!")
                return
            
            order.status = 'paid'
            order.provider_invoice_id = str(trans_id or '')
            order.save(update_fields=['status', 'provider_invoice_id', 'updated_at'])
            print(f"[PAYME] Order PAID bo'ldi!")
            
            self._activate_subscription(order.user, order.tariff)
            print(f"[PAYME] Obuna aktivlashtirildi!")
            
        except PaymentTransaction.DoesNotExist:
            print(f"[PAYME ERROR] Order topilmadi: {order_id}")
        except Exception as e:
            print(f"[PAYME ERROR] {e}")

    def handle_cancelled_payment(self, params, result, *args, **kwargs):
        """TO'LOV BEKOR QILINDI"""
        logger.info(f"[PAYME WEBHOOK] Bekor: {params}")
        
        try:
            order_id = params.get('account', {}).get('order_id')
            order = PaymentTransaction.objects.get(
                order_id=order_id,
                provider='payme'
            )
            order.status = 'cancelled'
            order.save(update_fields=['status', 'updated_at'])
            logger.info(f"[PAYME] Order cancelled: {order.order_id}")
        except Exception as e:
            logger.error(f"[PAYME ERROR] {e}")
    
    def _activate_subscription(self, user, tariff):
        """OBUNANI AKTIVLASHTIRISH - DUBLIKAT HIMOYASI BILAN"""
        from django.db import transaction
        
        now = timezone.now()
        
        print(f"[SUBSCRIPTION] User={user.id}, Tariff={tariff.name}, Days={tariff.duration_days}")
        
        with transaction.atomic():
            # Aktiv obuna bormi? (select_for_update bilan lock qilamiz)
            active_sub = ClientTariff.objects.select_for_update().filter(
                user=user,
                status='active',
                expires_at__gt=now
            ).first()
            
            if active_sub:
                # UZAYTIRISH
                new_expires = active_sub.expires_at + timedelta(days=tariff.duration_days)
                active_sub.expires_at = new_expires
                active_sub.save(update_fields=['expires_at', 'updated_at'])
                print(f"[SUBSCRIPTION] UZAYTIRILDI: yangi muddat {new_expires.date()}")
            else:
                # Oxirgi 1 daqiqada yaratilgan obuna bormi? (dublikat himoyasi)
                recent_sub = ClientTariff.objects.filter(
                    user=user,
                    created_at__gte=now - timedelta(minutes=1)
                ).first()
                
                if recent_sub:
                    print(f"[SUBSCRIPTION] DUBLIKAT! Oxirgi 1 daqiqada yaratilgan: {recent_sub.id}")
                    return
                
                # Eski obunalarni expired qilish
                ClientTariff.objects.filter(user=user, status='active').update(status='expired')
                
                # YANGI OBUNA
                new_expires = now + timedelta(days=tariff.duration_days)
                ClientTariff.objects.create(
                    user=user,
                    tariff=tariff,
                    status='active',
                    expires_at=new_expires
                )
                print(f"[SUBSCRIPTION] YANGI OBUNA: {tariff.duration_days} kun, tugash: {new_expires.date()}")
            