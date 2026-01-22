# ============================================
# users/permissions.py - YANGI FAYL YARATING!
# ============================================
from rest_framework.permissions import BasePermission
from django.utils import timezone
from tariffs.models import ClientTariff


class HasActiveTariff(BasePermission):
    """
    Faqat aktiv obunasi bor userlar AI dan foydalana oladi.
    """     
    message = "Sizda aktiv obuna yo'q. Iltimos, tarif sotib oling."
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Vaqti o'tgan obunalarni expired qilamiz
        ClientTariff.objects.filter(
            user=request.user,
            status="active",
            expires_at__lte=timezone.now()
        ).update(status="expired")
        
        # Haqiqiy aktiv obuna borligini tekshiramiz
        has_active = ClientTariff.objects.filter(
            user=request.user,
            status="active",
            expires_at__gt=timezone.now()
        ).exists()
        
        return has_active
