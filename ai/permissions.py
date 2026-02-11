# ============================================
# ai/permissions.py - TO'LIQ
# ============================================
from rest_framework.permissions import BasePermission
from tariffs.utils import get_active_subscription


class HasActiveSubscription(BasePermission):
    """
    Faqat aktiv obunasi bor foydalanuvchilar
    
    Chat uchun obuna majburiy!
    """
    message = "🔒 Sizda aktiv obuna yo'q. Iltimos, tarif sotib oling va obuna bo'ling. Tarifflar https://xannaofficial.uz/tariffs/list"

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            self.message = "🔒 Iltimos, avval tizimga kiring."
            return False
        
        subscription = get_active_subscription(request.user)
        
        if subscription:
            request.subscription = subscription
            return True
        
        return False