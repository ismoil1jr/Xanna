# ============================================
# tariffs/models.py - TUZATILGAN
# ============================================
from django.conf import settings
from django.db import models
from django.utils import timezone
from datetime import timedelta


class ClientTariff(models.Model):
    STATUS_CHOICES = (
        ("active", "Active"),
        ("expired", "Expired"),
        ("cancelled", "Cancelled"),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="client_tariffs"
    )

    tariff = models.ForeignKey(
        "tariffs.Tariff",
        on_delete=models.PROTECT,
        related_name="client_tariffs"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="active"
    )

    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Client Tariff"
        verbose_name_plural = "Client Tariffs"

    def save(self, *args, **kwargs):
        # Agar yangi obuna va expires_at berilmagan bo'lsa
        if not self.pk and not self.expires_at:
            self.expires_at = timezone.now() + self.tariff.get_duration_timedelta()
        super().save(*args, **kwargs)

    def is_active(self):
        """Obuna haqiqatan ham aktiv yoki yo'qligini tekshiradi"""
        return self.status == "active" and (
            self.expires_at is None or self.expires_at > timezone.now()
        )
    
    def mark_as_expired_if_needed(self):
        """Agar vaqti o'tgan bo'lsa, statusni expired qiladi"""
        if self.status == "active" and self.expires_at and self.expires_at <= timezone.now():
            self.status = "expired"
            self.save(update_fields=['status'])
            return True
        return False

    def __str__(self):
        return f"{self.user} → {self.tariff.name} ({self.status})"


class Tariff(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    duration_days = models.PositiveIntegerField(default=90)
    is_active = models.BooleanField(default=True)
    
    # ✅ YANGI MAYDON
    allow_image_upload = models.BooleanField(
        default=False,
        verbose_name="Rasm yuklashga ruxsat",
        help_text="Premium tariflar uchun True"
    )
    class Meta:
        ordering = ['price']
        verbose_name = "Tariff"
        verbose_name_plural = "Tariffs"

    def get_duration_timedelta(self):
        return timedelta(days=self.duration_days)

    def __str__(self):
        return f"{self.name} - {self.price} so'm ({self.duration_days} kun)"
