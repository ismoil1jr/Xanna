# ============================================
# payment_payme/views.py - COMPLETE WITH TOKEN
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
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
from users.models import User

logger = logging.getLogger('payment_payme')

# Payme instance
payme = Payme(payme_id=settings.PAYME_ID)


# ============================================
# PAYME PAY VIEW (WITH TOKEN IN RETURN URL)
# ============================================

class PaymePayView(APIView):
    """
    PAYME ORQALI TO'LOV
    
    GET /api/payme/pay/<tariff_id>/?token=JWT_TOKEN
    
    ✅ FIXED: Token ni return_url ga qo'shadi
    """
    permission_classes = [AllowAny]
    
    def get(self, request, tariff_id):
        # ========================================
        # 1. TOKEN CHECK
        # ========================================
        token_str = request.GET.get('token')
        
        if not token_str:
            logger.error("[PAYME] Token yo'q!")
            return Response({
                'success': False,
                'error': 'Token talab qilinadi'
            }, status=401)
        
        try:
            # JWT token decode
            access_token = AccessToken(token_str)
            user_id = access_token['user_id']
            
            # User olish
            user = User.objects.get(id=user_id)
            logger.info(f"[PAYME] User: {user.id} - {user.get_full_name()}")
            
        except Exception as e:
            logger.error(f"[PAYME] Token invalid: {e}")
            return Response({
                'success': False,
                'error': 'Token yaroqsiz yoki muddati o\'tgan'
            }, status=401)
        
        # ========================================
        # 2. TARIFF CHECK
        # ========================================
        tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
        
        # ========================================
        # 3. ORDER YARATISH
        # ========================================
        order = PaymentTransaction.objects.create(
            user=user,
            tariff=tariff,
            amount=int(tariff.price * 100),  # tiyin
            provider='payme',
            status='pending'
        )
        
        logger.info(
            f"[PAYME] Order: {order.order_id}, "
            f"User: {user.id}, "
            f"Tariff: {tariff.name}, "
            f"Amount: {order.amount} tiyin"
        )
        
        # ========================================
        # 4. ✅ YANGI TOKEN YARATISH (to'lovdan keyin uchun)
        # ========================================
        try:
            # Refresh token yaratish
            refresh = RefreshToken.for_user(user)
            new_access_token = str(refresh.access_token)
            new_refresh_token = str(refresh)
            
            logger.info(f"[PAYME] New tokens generated for user {user.id}")
            
            # ========================================
            # 5. ✅ RETURN URL WITH TOKENS
            # ========================================
            site_url = getattr(settings, 'SITE_URL', 'https://xannaweb-z82r.vercel.app/home')
            
            # ✅ TOKEN NI URL GA QO'SHISH
            return_url = (
                f"{site_url}/?payment_status=success"
                f"&access_token={new_access_token}"
                f"&refresh_token={new_refresh_token}"
            )
            
            logger.info(f"[PAYME] Return URL: {return_url[:100]}...")
            
            # ========================================
            # 6. PAYME PAYMENT URL
            # ========================================
            payment_url = payme.initializer.generate_pay_link(
                id=order.order_id,
                amount=int(tariff.price * 100),
                return_url=return_url  # ← TOKEN BILAN!
            )
            
            logger.info(f"[PAYME] Redirect: {payment_url}")
            
            # Redirect to Payme
            return redirect(payment_url)
            
        except Exception as e:
            logger.error(f"[PAYME ERROR] {e}", exc_info=True)
            order.status = 'failed'
            order.save()
            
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
    
    POST /api/payme/webhook/
    """
    authentication_classes = []
    permission_classes = [AllowAny]
    
    def handle_successfully_payment(self, params, result, *args, **kwargs):
        """TO'LOV MUVAFFAQIYATLI"""
        logger.info("=" * 60)
        logger.info("[PAYME] ========== TO'LOV KELDI ==========")
        logger.info(f"[PAYME] Params: {params}")
        logger.info(f"[PAYME] Result: {result}")
        
        try:
            from payme.models import PaymeTransactions
            
            # Transaction ID
            trans_id = params.get('id') if isinstance(params, dict) else None
            logger.info(f"[PAYME] Transaction ID: {trans_id}")
            
            order_id = None
            
            # Order ID olish
            if trans_id:
                payme_trans = PaymeTransactions.objects.filter(
                    transaction_id=trans_id
                ).first()
                
                if payme_trans:
                    order_id = payme_trans.account_id
                    logger.info(f"[PAYME] account_id (order_id): {order_id}")
            
            if not order_id:
                logger.error("[PAYME] Order ID topilmadi!")
                return
            
            # Order olish
            order = PaymentTransaction.objects.get(
                order_id=order_id,
                provider='payme'
            )
            
            logger.info(f"[PAYME] Order topildi: {order.order_id}, status={order.status}")
            
            # Already paid?
            if order.status == 'paid':
                logger.info("[PAYME] Allaqachon paid!")
                return
            
            # Update order
            order.status = 'paid'
            order.provider_invoice_id = str(trans_id or '')
            order.save(update_fields=['status', 'provider_invoice_id'])
            
            logger.info("[PAYME] ✅ Order PAID!")
            
            # Activate subscription
            self._activate_subscription(order.user, order.tariff)
            
            logger.info("[PAYME] ✅✅✅ SUBSCRIPTION ACTIVE!")
            
        except PaymentTransaction.DoesNotExist:
            logger.error(f"[PAYME] Order topilmadi: {order_id}")
        except Exception as e:
            logger.error(f"[PAYME] ❌ Error: {e}", exc_info=True)

    def handle_cancelled_payment(self, params, result, *args, **kwargs):
        """TO'LOV BEKOR QILINDI"""
        logger.info(f"[PAYME] ========== BEKOR QILINDI ==========")
        logger.info(f"[PAYME] Params: {params}")
        
        try:
            order_id = params.get('account', {}).get('order_id')
            
            if order_id:
                order = PaymentTransaction.objects.get(
                    order_id=order_id,
                    provider='payme'
                )
                order.status = 'cancelled'
                order.save(update_fields=['status'])
                logger.info(f"[PAYME] Order cancelled: {order.order_id}")
            
        except PaymentTransaction.DoesNotExist:
            logger.error(f"[PAYME] Order not found: {order_id}")
        except Exception as e:
            logger.error(f"[PAYME] ❌ Error: {e}", exc_info=True)
    
    def _activate_subscription(self, user, tariff):
        """OBUNANI AKTIVLASHTIRISH"""
        from django.db import transaction as db_transaction
        
        now = timezone.now()
        
        logger.info(f"[SUBSCRIPTION] User: {user.phone_number}, Tariff: {tariff.name}")
        
        with db_transaction.atomic():
            active_sub = ClientTariff.objects.select_for_update().filter(
                user=user,
                status='active',
                expires_at__gt=now
            ).first()
            
            if active_sub:
                # UZAYTIRISH
                new_expires = active_sub.expires_at + timedelta(days=tariff.duration_days)
                active_sub.expires_at = new_expires
                active_sub.save(update_fields=['expires_at'])
                
                logger.info(f"[SUBSCRIPTION] ✅ Extended: +{tariff.duration_days} days = {new_expires.date()}")
            else:
                # YANGI OBUNA
                ClientTariff.objects.filter(user=user, status='active').update(status='expired')
                
                new_expires = now + timedelta(days=tariff.duration_days)
                ClientTariff.objects.create(
                    user=user,
                    tariff=tariff,
                    status='active',
                    expires_at=new_expires
                )
                
                logger.info(f"[SUBSCRIPTION] ✅ Created: {tariff.duration_days} days, {new_expires.date()}")