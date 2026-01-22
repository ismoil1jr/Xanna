# ============================================
# users/permissions.py
# ============================================
from rest_framework.permissions import BasePermission
from tariffs.utils import get_active_subscription


class HasActiveSubscription(BasePermission):
    """Faqat aktiv obunasi bor userlar"""
    message = "Sizda aktiv obuna yo'q. Iltimos, tarif sotib oling."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        subscription = get_active_subscription(request.user)
        
        if subscription:
            request.subscription = subscription
            return True
        
        return False


class IsVerified(BasePermission):
    """Faqat tasdiqlangan userlar"""
    message = "Akkauntingiz tasdiqlanmagan."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.is_verified