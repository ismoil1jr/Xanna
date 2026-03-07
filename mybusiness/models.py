from django.db import models
from django.conf import settings


class MyBusiness(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='my_business',
        verbose_name='Foydalanuvchi'
    )
    text = models.TextField(
        verbose_name='Biznes haqida'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Yuborilgan vaqt'
    )

    class Meta:
        verbose_name = "Mening Biznesim"
        verbose_name_plural = "Bizneslar"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.phone_number} — {self.created_at.strftime('%d.%m.%Y %H:%M')}"