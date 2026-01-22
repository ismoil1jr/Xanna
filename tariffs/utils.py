from django.utils import timezone
from tariffs.models import ClientTariff


def expire_old_subscriptions():
    """
    Vaqti o'tgan obunalarni avtomatik expired qilish
    """
    now = timezone.now()
    
    # Vaqti o'tgan aktiv obunalarni topish va expired qilish
    expired_count = ClientTariff.objects.filter(
        status="active",
        expires_at__lte=now
    ).update(status="expired")
    
    if expired_count > 0:
        print(f"✅ {expired_count} ta obuna expired qilindi")
    
    return expired_count


def get_active_subscription(user):
    """
    Userning HAQIQIY aktiv obunasini qaytaradi
    Avval vaqti o'tganlarni expired qiladi
    """
    now = timezone.now()
    
    # 1. Bu userning vaqti o'tgan obunalarini expired qilish
    ClientTariff.objects.filter(
        user=user,
        status="active",
        expires_at__lte=now
    ).update(status="expired")
    
    # 2. Haqiqiy aktiv obunani qaytarish
    return ClientTariff.objects.filter(
        user=user,
        status="active",
        expires_at__gt=now
    ).first()


def check_user_has_subscription(user):
    """
    User obuna borligini tekshirish
    """
    subscription = get_active_subscription(user)
    
    if not subscription:
        return {
            "has_subscription": False,
            "subscription": None,
            "message": "Sizda aktiv obuna yo'q. Iltimos, tarif sotib oling.",
            "can_purchase": True
        }
    
    days_remaining = (subscription.expires_at - timezone.now()).days
    
    return {
        "has_subscription": True,
        "subscription": subscription,
        "expires_at": subscription.expires_at,
        "days_remaining": max(days_remaining, 0),
        "message": "Obuna aktiv",
        "can_purchase": True  # Har doim yangi obuna sotib olish mumkin
    }
