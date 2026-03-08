from django.db import models
from django.conf import settings


class BirthdayWish(models.Model):
    """Yuborilgan tug'ilgan kun tabriklarini saqlaydi"""
    user       = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='birthday_wishes',
        verbose_name='Foydalanuvchi'
    )
    message    = models.TextField(verbose_name='Tabriklash matni')
    sent_at    = models.DateTimeField(auto_now_add=True, verbose_name='Yuborilgan vaqt')
    year       = models.IntegerField(verbose_name='Yil')  # har yili 1 marta

    class Meta:
        verbose_name        = 'Tug\'ilgan kun tabrigi'
        verbose_name_plural = 'Tug\'ilgan kun tabriklari'
        unique_together     = ['user', 'year']  # bir yilda 1 marta
        ordering            = ['-sent_at']

    def __str__(self):
        return f"{self.user.phone_number} — {self.year}"


class FCMToken(models.Model):
    """User qurilmasining FCM token i"""
    user       = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='fcm_tokens',
        verbose_name='Foydalanuvchi'
    )
    token      = models.TextField(verbose_name='FCM Token')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name        = 'FCM Token'
        verbose_name_plural = 'FCM Tokenlar'
        unique_together     = ['user', 'token']

    def __str__(self):
        return f"{self.user.phone_number} — {self.token[:20]}..."