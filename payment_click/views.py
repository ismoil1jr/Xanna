# ============================================
# payment_click/views.py - SODDA VERSIYA
# ============================================
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404, redirect
from django.conf import settings
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db import transaction
from datetime import timedelta
import logging
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import AccessToken
from users.models import User


from click_up import ClickUp
from click_up.views import ClickWebhook

from payment.models import PaymentTransaction
from tariffs.models import Tariff, ClientTariff

# Logger
logger = logging.getLogger('payment_click')

# Click instance
click_up = ClickUp(
    service_id=settings.CLICK_SERVICE_ID,
    merchant_id=settings.CLICK_MERCHANT_ID,
    secret_key=settings.CLICK_SECRET_KEY
)


# ============================================
# CLICK PAY VIEW
# ============================================

class ClickPayView(APIView):
    """
    CLICK TO'LOV (Token via Query Param)
    
    GET /api/click/pay/<tariff_id>/?token=JWT_TOKEN
    """
    permission_classes = [AllowAny]
    
    def get(self, request, tariff_id):
        # TOKEN CHECK
        token_str = request.GET.get('token')
        
        if not token_str:
            return Response({
                'success': False,
                'error': 'Token talab qilinadi'
            }, status=401)
        
        try:
            access_token = AccessToken(token_str)
            user = User.objects.get(id=access_token['user_id'])
        except Exception as e:
            logger.error(f"[CLICK] Token error: {e}")
            return Response({
                'success': False,
                'error': 'Token yaroqsiz'
            }, status=401)
        
        # TARIFF
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        # ORDER
        order = PaymentTransaction.objects.create(
            user=user,
            tariff=tariff,
            amount=int(tariff.price * 100),
            provider='click',
            status='pending'
        )

        logger.info(f"[CLICK] Order yaratildi: {order.order_id}, User: {user.phone_number}, Amount: {order.amount}")
        
        try:
            # Return URL
            site_url = getattr(settings, 'SITE_URL', 'https://xannaofficial.uz')
            return_url = f"{site_url}/"
            
            # Click payment URL
            payment_url = click_up.initializer.generate_pay_link(
                id=order.order_id,
                amount=int(tariff.price * 100),
                return_url=return_url
            )
            
            logger.info(f"[CLICK] Redirect: {payment_url}")
            
            # Redirect to Click
            return redirect(payment_url)
            
        except Exception as e:
            logger.error(f"[CLICK ERROR] {e}")
            order.status = 'failed'
            order.save()
            
            from rest_framework.response import Response
            return Response({'success': False, 'error': str(e)}, status=500)


# ============================================
# CLICK WEBHOOK
# ============================================

# payment_click/views.py

from click_up.views import ClickWebhook

@method_decorator(csrf_exempt, name='dispatch')
class ClickWebhookAPIView(ClickWebhook):
    """
    CLICK WEBHOOK
    
    ✅ IMPORTANT: Must inherit from ClickWebhook!
    ✅ Methods: successfully_payment, cancelled_payment
    """
    
    def successfully_payment(self, params):
        """
        TO'LOV MUVAFFAQIYATLI
        
        ✅ CRITICAL: Do NOT return anything!
        Click kutubxonasi o'zi response qaytaradi!
        """
        logger.info(f"[CLICK WEBHOOK] ========== TO'LOV KELDI ==========")
        logger.info(f"[CLICK] click_trans_id: {params.click_trans_id}")
        logger.info(f"[CLICK] order_id: {params.merchant_trans_id}")
        logger.info(f"[CLICK] amount: {params.amount}")
        
        try:
            # Order topish
            order = PaymentTransaction.objects.select_related('user', 'tariff').get(
                order_id=params.merchant_trans_id,
                provider='click'
            )
            
            logger.info(f"[CLICK] Order found: {order.order_id}, Status: {order.status}")
            
            # Allaqachon paid?
            if order.status == 'paid':
                logger.warning(f"[CLICK] Already paid!")
                return  # ← JUST RETURN (no value!)
            
            # Atomic transaction
            with transaction.atomic():
                # Order = paid
                order.status = 'paid'
                order.provider_invoice_id = str(params.click_trans_id)
                order.save()
                
                logger.info(f"[CLICK] ✅ Order PAID!")
                
                # Obuna aktivlashtirish
                self._activate_subscription(order.user, order.tariff)
                
                logger.info(f"[CLICK] ✅ SUBSCRIPTION ACTIVE!")
            
        except PaymentTransaction.DoesNotExist:
            logger.error(f"[CLICK] Order not found: {params.merchant_trans_id}")
            # ❌ DO NOT raise exception - let Click handle it
        except Exception as e:
            logger.error(f"[CLICK ERROR] {e}", exc_info=True)
            # ❌ DO NOT raise exception - let Click handle it
    
    def cancelled_payment(self, params):
        """
        TO'LOV BEKOR QILINDI
        
        ✅ CRITICAL: Do NOT return anything!
        """
        logger.warning(f"[CLICK] Payment cancelled: {params.click_trans_id}")
        
        try:
            order = PaymentTransaction.objects.get(
                order_id=params.merchant_trans_id,
                provider='click'
            )
            
            if order.status == 'pending':
                order.status = 'cancelled'
                order.save()
                logger.info(f"[CLICK] Order cancelled: {order.order_id}")
                
        except Exception as e:
            logger.error(f"[CLICK ERROR] {e}")
    
    def _activate_subscription(self, user, tariff):
        """SUBSCRIPTION ACTIVATION"""
        from django.db import transaction
        from datetime import timedelta
        from django.utils import timezone
        from tariffs.models import ClientTariff
        
        now = timezone.now()
        
        logger.info(
            f"[SUBSCRIPTION] User: {user.phone_number}, "
            f"Tariff: {tariff.name}, "
            f"Days: {tariff.duration_days}"
        )
        
        # Active subscription?
        active_sub = ClientTariff.objects.filter(
            user=user,
            status='active',
            expires_at__gt=now
        ).first()
        
        if active_sub:
            # EXTEND
            new_expires = active_sub.expires_at + timedelta(days=tariff.duration_days)
            active_sub.expires_at = new_expires
            active_sub.save()
            
            logger.info(
                f"[SUBSCRIPTION] ✅ EXTENDED: "
                f"+{tariff.duration_days} days → {new_expires}"
            )
        else:
            # NEW SUBSCRIPTION
            ClientTariff.objects.filter(user=user, status='active').update(status='expired')
            
            new_expires = now + timedelta(days=tariff.duration_days)
            ClientTariff.objects.create(
                user=user,
                tariff=tariff,
                status='active',
                expires_at=new_expires
            )
            
            logger.info(
                f"[SUBSCRIPTION] ✅ NEW: "
                f"{tariff.duration_days} days → {new_expires}"
            )