from payme.views import PaymeWebHookAPIView
from django.utils import timezone
from payment.models import PaymentTransaction
from tariffs.models import ClientTariff
from datetime import timedelta



class BasePaymeWebhookView(PaymeWebHookAPIView):
    """
    Base Payme webhook view to handle common functionality
    """

    def get_account_id(self, params):
        """
        Return account ID from the webhook parameters
        """
        return params.get("account_id")
    

# ============================================
# PAYME TO'LOV TIZIMI - TO'LIQ
# ============================================


# ============================================
# 1. payment/views.py - PAYME WEBHOOK
# ============================================
# from payme.views import PaymeWebHookAPIView
# from django.utils import timezone
# import logging

# from payment.models import PaymentTransaction
# from tariffs.models import ClientTariff

# logger = logging.getLogger('payment_payme')


# class PaymeWebhookView(PaymeWebHookAPIView):
#     """
#     Payme webhook - to'lov natijalarini qabul qilish
    
#     PAYME STATES:
#     1 = checking    - To'lovni tekshirish
#     2 = created     - Tranzaksiya yaratildi
#     4 = done        - To'lov muvaffaqiyatli
#     5 = cancelled   - Bekor qilindi
#     """

#     def successfully_payment(self, params, transaction):
#         """
#         ✅ To'lov muvaffaqiyatli (state = 4)
#         Bu metod Payme tomonidan chaqiriladi
#         """
#         logger.info(f"🔔 Payme webhook: transaction_id={transaction.transaction_id}")
        
#         try:
#             # PaymentTransaction topish
#             tx = PaymentTransaction.objects.get(
#                 id=transaction.account_id,
#                 provider="payme"
#             )
#             logger.info(f"✅ PaymentTransaction topildi: {tx.id}")
            
#         except PaymentTransaction.DoesNotExist:
#             logger.error(f"❌ PaymentTransaction topilmadi: {transaction.account_id}")
#             return

#         # Qayta ishlamaslik
#         if tx.status == "paid":
#             logger.warning(f"⚠️ Allaqachon paid: {tx.id}")
#             return

#         # To'lovni paid qilish
#         tx.status = "paid"
#         tx.provider_invoice_id = transaction.transaction_id
#         tx.save(update_fields=["status", "provider_invoice_id"])
#         logger.info(f"✅ Payment paid qilindi: {tx.id}")

#         # Obunani aktivlashtirish
#         self._activate_subscription(tx.user, tx.tariff)

#     def cancelled_payment(self, params, transaction):
#         """
#         ❌ To'lov bekor qilindi (state = 5)
#         """
#         logger.info(f"❌ Payme to'lov bekor qilindi: {transaction.transaction_id}")
        
#         try:
#             tx = PaymentTransaction.objects.get(
#                 id=transaction.account_id,
#                 provider="payme"
#             )
#         except PaymentTransaction.DoesNotExist:
#             return

#         # Qayta ishlamaslik
#         if tx.status == "cancelled":
#             return

#         tx.status = "cancelled"
#         tx.save(update_fields=["status"])
#         logger.info(f"✅ Payment cancelled: {tx.id}")
    
#     def _activate_subscription(self, user, tariff):
#         """
#         Obunani aktivlashtirish yoki uzaytirish
        
#         LOGIKA:
#         1. Agar aktiv obuna bor -> vaqtini uzaytirish
#         2. Agar aktiv obuna yo'q -> yangi yaratish
#         """
#         now = timezone.now()
        
#         logger.info(f"📦 Obuna aktivlashtirish: User={user}, Tariff={tariff.name}")
        
#         # Aktiv obunani topish
#         active_subscription = ClientTariff.objects.filter(
#             user=user,
#             status="active",
#             expires_at__gt=now
#         ).first()
        
#         if active_subscription:
#             # ✅ UZAYTIRISH
#             old_expires = active_subscription.expires_at
#             new_expires = old_expires + tariff.get_duration_timedelta()
            
#             active_subscription.expires_at = new_expires
#             active_subscription.save(update_fields=['expires_at'])
            
#             logger.info(f"✅ OBUNA UZAYTIRILDI:")
#             logger.info(f"   Eski: {old_expires}")
#             logger.info(f"   Yangi: {new_expires}")
#             logger.info(f"   Qo'shildi: {tariff.duration_days} kun")
            
#         else:
#             # ✅ YANGI YARATISH
#             logger.info(f"ℹ️ Yangi obuna yaratilmoqda...")
            
#             # Eski obunalarni expired qilish
#             ClientTariff.objects.filter(
#                 user=user,
#                 status="active"
#             ).update(status="expired")
            
#             # Yangi obuna
#             new_expires = now + tariff.get_duration_timedelta()
            
#             ClientTariff.objects.create(
#                 user=user,
#                 tariff=tariff,
#                 status="active",
#                 expires_at=new_expires
#             )
            
#             logger.info(f"✅ YANGI OBUNA YARATILDI:")
#             logger.info(f"   Muddat: {new_expires}")
#             logger.info(f"   Kunlar: {tariff.duration_days}")

