# users/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Kontent
from birthday.models import FCMToken
from birthday.fcm_service import send_push_notification


@receiver(post_save, sender=Kontent)
def kontent_yaratilganda_push_yuborish(sender, instance, created, **kwargs):
    if not created:
        return

    tokens = FCMToken.objects.select_related('user').filter(
        user__is_active=True
    )

    title = f"🆕 Yangi kontent: {instance.title[:40]}"
    body  = instance.description[:100] + "..." if len(instance.description) > 100 else instance.description

    sent = 0
    for fcm in tokens:
        result = send_push_notification(fcm.token, title, body)
        if result:
            sent += 1

    print(f"[PUSH] '{instance.title}' — {sent} ta userlarga yuborildi")
