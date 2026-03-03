from django.db import models
from django.conf import settings


class Winner(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='wins'
    )
    tariff_name = models.CharField(max_length=100, default='—')
    selected_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-selected_at']
        verbose_name = "G'olib"
        verbose_name_plural = "G'oliblar"

    def __str__(self):
        return f"{self.user.phone_number} — {self.selected_at.strftime('%d.%m.%Y %H:%M')}"