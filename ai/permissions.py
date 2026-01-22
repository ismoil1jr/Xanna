# ============================================
# ai/permissions.py - SUBSCRIPTION PERMISSIONS
# ============================================
from rest_framework.permissions import BasePermission
from tariffs.utils import get_active_subscription


class HasActiveSubscription(BasePermission):
    """
    Faqat aktiv obunasi bor foydalanuvchilar
    
    AI chat dan foydalanish uchun obuna kerak.
    
    Usage:
        permission_classes = [IsAuthenticated, HasActiveSubscription]
    
    Request ga qo'shiladi:
        request.subscription = ClientTariff object
    """
    message = "Sizda aktiv obuna yo'q. Iltimos, tarif sotib oling."

    def has_permission(self, request, view):
        # Auth tekshirish
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Obuna tekshirish
        subscription = get_active_subscription(request.user)
        
        if subscription:
            # Request ga biriktirish (view larda ishlatish uchun)
            request.subscription = subscription
            return True
        
        return False


class CanUploadImage(BasePermission):
    """
    Rasm yuklash ruxsati
    
    Faqat Premium tarif egalari rasm yuklashi mumkin.
    Tariff modelida allow_image_upload field bo'lishi kerak.
    
    Usage:
        permission_classes = [IsAuthenticated, HasActiveSubscription, CanUploadImage]
    """
    message = "Rasm yuklash uchun Premium tarifga obuna bo'ling."

    def has_permission(self, request, view):
        # Auth tekshirish
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Obuna tekshirish
        subscription = get_active_subscription(request.user)
        
        if not subscription:
            return False
        
        # Tarif rasm yuklashga ruxsat beradimi?
        # Agar Tariff modelda bunday field bo'lmasa, True qaytaradi
        return getattr(subscription.tariff, 'allow_image_upload', True)