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


# # payment_click/views.py - CUSTOM WEBHOOK

import hashlib
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.conf import settings
import logging

logger = logging.getLogger('payment_click')


# ============================================
# payment_click/views.py - SIGNATURE FIX
# ============================================

def verify_click_signature(params, secret_key):
    """
    Click signature verification
    
    ACTION 0 (Prepare):
    MD5(click_trans_id + service_id + secret_key + merchant_trans_id + amount + action + sign_time)
    
    ACTION 1 (Complete):
    MD5(click_trans_id + service_id + secret_key + merchant_trans_id + merchant_prepare_id + amount + action + sign_time)
    """
    action = int(params.get('action', 0))
    
    if action == 0:
        # ACTION 0: PREPARE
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
        # ACTION 1: COMPLETE (includes merchant_prepare_id!)
        sign_string = (
            f"{params.get('click_trans_id')}"
            f"{params.get('service_id')}"
            f"{secret_key}"
            f"{params.get('merchant_trans_id')}"
            f"{params.get('merchant_prepare_id')}"  # ← ADD THIS!
            f"{params.get('amount')}"
            f"{params.get('action')}"
            f"{params.get('sign_time')}"
        )
    else:
        return False
    
    expected_sign = hashlib.md5(sign_string.encode()).hexdigest()
    return expected_sign == params.get('sign_string')


@method_decorator(csrf_exempt, name='dispatch')
class ClickWebhookAPIView(View):
    """
    CUSTOM CLICK WEBHOOK (without click_up library)
    
    POST /api/click/webhook/
    """
    
    def post(self, request):
        """Handle Click webhook"""
        
        # Get params
        params = request.POST.dict()
        
        logger.info("=" * 60)
        logger.info("[CLICK] ========== NEW WEBHOOK ==========")
        logger.info(f"[CLICK] Params: {params}")
        
        # ========================================
        # SIGNATURE VERIFICATION
        # ========================================
        if not verify_click_signature(params, settings.CLICK_SECRET_KEY):
            logger.error("[CLICK] ❌ Invalid signature!")
            return JsonResponse({
                'error': -1,
                'error_note': 'Invalid signature'
            })
        
        logger.info("[CLICK] ✅ Signature valid")
        
        # ========================================
        # EXTRACT DATA
        # ========================================
        action = int(params.get('action', 0))
        click_trans_id = params.get('click_trans_id')
        order_id = params.get('merchant_trans_id')  # ← OUR order_id!
        amount = int(params.get('amount', 0))
        error = int(params.get('error', 0))
        
        logger.info(f"[CLICK] Action: {action}")
        logger.info(f"[CLICK] Order ID: {order_id}")
        logger.info(f"[CLICK] Amount: {amount}")
        logger.info(f"[CLICK] Error: {error}")
        
        # ========================================
        # ACTION 0: PREPARE (CHECK)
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
                    return JsonResponse({
                        'error': -2,
                        'error_note': 'Incorrect amount'
                    })
                
                # Already paid?
                if order.status == 'paid':
                    logger.info("[CLICK] Already paid")
                    return JsonResponse({
                        'error': -4,
                        'error_note': 'Already paid'
                    })
                
                # Success
                logger.info("[CLICK] ✅ Prepare OK")
                return JsonResponse({
                    'click_trans_id': click_trans_id,
                    'merchant_trans_id': order_id,
                    'merchant_prepare_id': order.pk,  # Django auto ID
                    'error': 0,
                    'error_note': 'Success'
                })
                
            except PaymentTransaction.DoesNotExist:
                logger.error(f"[CLICK] Order not found: {order_id}")
                return JsonResponse({
                    'error': -5,
                    'error_note': 'Order not found'
                })
        
        # ========================================
        # ACTION 1: COMPLETE (PAYMENT)
        # ========================================
        elif action == 1:
            logger.info("[CLICK] Action 1: COMPLETE")
            
            # Error from Click?
            if error < 0:
                logger.error(f"[CLICK] Click error: {error}")
                return JsonResponse({
                    'error': -9,
                    'error_note': 'Transaction cancelled'
                })
            
            try:
                order = PaymentTransaction.objects.select_related('user', 'tariff').get(
                    order_id=order_id,
                    provider='click'
                )
                
                logger.info(f"[CLICK] Order found: {order_id}")
                logger.info(f"[CLICK] Status: {order.status}")
                
                # Already paid?
                if order.status == 'paid':
                    logger.info("[CLICK] ✅ Already paid (idempotent)")
                    return JsonResponse({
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
                
                return JsonResponse({
                    'click_trans_id': click_trans_id,
                    'merchant_trans_id': order_id,
                    'merchant_confirm_id': order.pk,
                    'error': 0,
                    'error_note': 'Success'
                })
                
            except PaymentTransaction.DoesNotExist:
                logger.error(f"[CLICK] Order not found: {order_id}")
                return JsonResponse({
                    'error': -5,
                    'error_note': 'Order not found'
                })
            except Exception as e:
                logger.error(f"[CLICK] ❌ Error: {e}", exc_info=True)
                return JsonResponse({
                    'error': -9,
                    'error_note': f'Internal error: {str(e)}'
                })
        
        # Unknown action
        else:
            logger.error(f"[CLICK] Unknown action: {action}")
            return JsonResponse({
                'error': -3,
                'error_note': 'Action not found'
            })
    
    def _activate_subscription(self, user, tariff):
        """Activate subscription"""
        from django.utils import timezone
        from datetime import timedelta
        from tariffs.models import ClientTariff
        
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