# ============================================
# payment_click/views.py - SWAGGER COMPATIBLE
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from django.shortcuts import get_object_or_404, redirect
from django.conf import settings
from django.utils import timezone
from django.db import transaction
from datetime import timedelta
import hashlib
import logging

from click_up import ClickUp

from payment.models import PaymentTransaction
from tariffs.models import Tariff, ClientTariff
from users.models import User

# Logger
logger = logging.getLogger('payment_click')

# Click instance
click_up = ClickUp(
    service_id=settings.CLICK_SERVICE_ID,
    merchant_id=settings.CLICK_MERCHANT_ID,
    secret_key=settings.CLICK_SECRET_KEY
)


# ============================================
# CLICK PAY VIEW (WITH TOKEN IN RETURN URL)
# ============================================

class ClickPayView(APIView):
    """
    CLICK TO'LOV (Token via Query Param)
    
    GET /api/click/pay/<tariff_id>/?token=JWT_TOKEN
    
    ✅ FIXED: Token ni return_url ga qo'shadi
    """
    permission_classes = [AllowAny]
    
    def get(self, request, tariff_id):
        # ========================================
        # 1. TOKEN CHECK
        # ========================================
        token_str = request.GET.get('token')
        
        if not token_str:
            logger.error("[CLICK] Token yo'q!")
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
            logger.info(f"[CLICK] User: {user.id} - {user.get_full_name()}")
            
        except Exception as e:
            logger.error(f"[CLICK] Token invalid: {e}")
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
            provider='click',
            status='pending'
        )
        
        logger.info(
            f"[CLICK] Order: {order.order_id}, "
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
            
            logger.info(f"[CLICK] New tokens generated for user {user.id}")
            
            # ========================================
            # 5. ✅ RETURN URL WITH TOKENS
            # ========================================
            site_url = getattr(settings, 'SITE_URL', 'https://xannaofficial.uz/home')
            
            # ✅ TOKEN NI URL GA QO'SHISH
            return_url = (
                f"{site_url}?payment_status=success"
                f"&access_token={new_access_token}"
                f"&refresh_token={new_refresh_token}"
            )
            
            logger.info(f"[CLICK] Return URL: {return_url[:100]}...")
            
            # ========================================
            # 6. CLICK PAYMENT URL
            # ========================================
            payment_url = click_up.initializer.generate_pay_link(
                id=order.order_id,
                amount=int(tariff.price * 100),
                return_url=return_url  # ← TOKEN BILAN!
            )
            
            logger.info(f"[CLICK] Redirect: {payment_url}")
            
            # Redirect to Click
            return redirect(payment_url)
            
        except Exception as e:
            logger.error(f"[CLICK ERROR] {e}", exc_info=True)
            order.status = 'failed'
            order.save()
            
            return Response({
                'success': False,
                'error': f'To\'lov tizimida xatolik: {str(e)}'
            }, status=500)


# ============================================
# CLICK WEBHOOK (✅ DRF APIView)
# ============================================

def verify_click_signature(params, secret_key):
    """
    Click signature verification
    
    ACTION 0: click_trans_id + service_id + secret_key + merchant_trans_id + amount + action + sign_time
    ACTION 1: click_trans_id + service_id + secret_key + merchant_trans_id + merchant_prepare_id + amount + action + sign_time
    """
    action = int(params.get('action', 0))
    
    if action == 0:
        sign_string = (
            f"{params.get('click_trans_id')}"
            f"{params.get('service_id')}"
            f"{secret_key}"
            f"{params.get('merchant_trans_id')}"
            f"{params.get('amount')}"
            f"{params.get('action')}"
            f"{params.get('sign_time')}"
        )
    elif action == 1:
        sign_string = (
            f"{params.get('click_trans_id')}"
            f"{params.get('service_id')}"
            f"{secret_key}"
            f"{params.get('merchant_trans_id')}"
            f"{params.get('merchant_prepare_id')}"
            f"{params.get('amount')}"
            f"{params.get('action')}"
            f"{params.get('sign_time')}"
        )
    else:
        return False
    
    expected_sign = hashlib.md5(sign_string.encode()).hexdigest()
    return expected_sign == params.get('sign_string')


class ClickWebhookAPIView(APIView):
    """
    ✅ CLICK WEBHOOK (DRF APIView for Swagger)
    
    POST /api/click/webhook/
    
    Click payment system webhook handler.
    Receives payment notifications from Click.
    """
    permission_classes = [AllowAny]
    authentication_classes = []  # No auth for webhooks
    
    def post(self, request):
        """
        Handle Click webhook notifications
        
        Processes payment prepare (action=0) and complete (action=1) callbacks.
        """
        params = request.data if hasattr(request, 'data') else request.POST.dict()
        
        logger.info("=" * 60)
        logger.info("[CLICK] ========== NEW WEBHOOK ==========")
        logger.info(f"[CLICK] Params: {params}")
        
        # Signature verification
        if not verify_click_signature(params, settings.CLICK_SECRET_KEY):
            logger.error("[CLICK] ❌ Invalid signature!")
            return Response({
                'error': -1,
                'error_note': 'Invalid signature'
            })
        
        logger.info("[CLICK] ✅ Signature valid")
        
        # Extract data
        action = int(params.get('action', 0))
        click_trans_id = params.get('click_trans_id')
        order_id = params.get('merchant_trans_id')
        amount = int(params.get('amount', 0))
        error = int(params.get('error', 0))
        
        logger.info(f"[CLICK] Action: {action}")
        logger.info(f"[CLICK] Order ID: {order_id}")
        logger.info(f"[CLICK] Amount: {amount}")
        logger.info(f"[CLICK] Error: {error}")
        
        # ========================================
        # ACTION 0: PREPARE
        # ========================================
        if action == 0:
            logger.info("[CLICK] Action 0: PREPARE")
            
            try:
                order = PaymentTransaction.objects.get(
                    order_id=order_id,
                    provider='click'
                )
                
                # Amount check
                if order.amount != amount:
                    logger.error(f"[CLICK] Amount mismatch: {order.amount} != {amount}")
                    return Response({
                        'error': -2,
                        'error_note': 'Incorrect amount'
                    })
                
                # Already paid?
                if order.status == 'paid':
                    logger.info("[CLICK] Already paid")
                    return Response({
                        'error': -4,
                        'error_note': 'Already paid'
                    })
                
                logger.info("[CLICK] ✅ Prepare OK")
                return Response({
                    'click_trans_id': click_trans_id,
                    'merchant_trans_id': order_id,
                    'merchant_prepare_id': order.pk,
                    'error': 0,
                    'error_note': 'Success'
                })
                
            except PaymentTransaction.DoesNotExist:
                logger.error(f"[CLICK] Order not found: {order_id}")
                return Response({
                    'error': -5,
                    'error_note': 'Order not found'
                })
        
        # ========================================
        # ACTION 1: COMPLETE
        # ========================================
        elif action == 1:
            logger.info("[CLICK] Action 1: COMPLETE")
            
            if error < 0:
                logger.error(f"[CLICK] Click error: {error}")
                return Response({
                    'error': -9,
                    'error_note': 'Transaction cancelled'
                })
            
            try:
                order = PaymentTransaction.objects.select_related('user', 'tariff').get(
                    order_id=order_id,
                    provider='click'
                )
                
                logger.info(f"[CLICK] Order found: {order.pk}")
                logger.info(f"[CLICK] Status: {order.status}")
                
                if order.status == 'paid':
                    logger.info("[CLICK] ✅ Already paid (idempotent)")
                    return Response({
                        'click_trans_id': click_trans_id,
                        'merchant_trans_id': order_id,
                        'merchant_confirm_id': order.pk,
                        'error': 0,
                        'error_note': 'Success'
                    })
                
                # Process payment
                with transaction.atomic():
                    order.status = 'paid'
                    order.provider_invoice_id = str(click_trans_id)
                    order.save()
                    
                    logger.info("[CLICK] ✅ Order PAID")
                    
                    # Activate subscription
                    self._activate_subscription(order.user, order.tariff)
                    
                    logger.info("[CLICK] ✅✅✅ SUBSCRIPTION ACTIVE!")
                
                return Response({
                    'click_trans_id': click_trans_id,
                    'merchant_trans_id': order_id,
                    'merchant_confirm_id': order.pk,
                    'error': 0,
                    'error_note': 'Success'
                })
                
            except PaymentTransaction.DoesNotExist:
                logger.error(f"[CLICK] Order not found: {order_id}")
                return Response({
                    'error': -5,
                    'error_note': 'Order not found'
                })
            except Exception as e:
                logger.error(f"[CLICK] ❌ Error: {e}", exc_info=True)
                return Response({
                    'error': -9,
                    'error_note': f'Internal error: {str(e)}'
                })
        
        else:
            logger.error(f"[CLICK] Unknown action: {action}")
            return Response({
                'error': -3,
                'error_note': 'Action not found'
            })
    
    def _activate_subscription(self, user, tariff):
        """Activate subscription"""
        now = timezone.now()
        
        logger.info(f"[SUBSCRIPTION] User: {user.phone_number}, Tariff: {tariff.name}")
        
        active_sub = ClientTariff.objects.filter(
            user=user,
            status='active',
            expires_at__gt=now
        ).first()
        
        if active_sub:
            # Extend
            active_sub.expires_at += timedelta(days=tariff.duration_days)
            active_sub.save()
            logger.info(f"[SUBSCRIPTION] ✅ Extended: +{tariff.duration_days} days")
        else:
            # New
            ClientTariff.objects.filter(user=user, status='active').update(status='expired')
            ClientTariff.objects.create(
                user=user,
                tariff=tariff,
                status='active',
                expires_at=now + timedelta(days=tariff.duration_days)
            )
            logger.info(f"[SUBSCRIPTION] ✅ Created: {tariff.duration_days} days")