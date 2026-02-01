# ============================================
# CLICK TO'LOV TIZIMI - TO'LIQ (Mavjud model bilan)
# ============================================


# ============================================
# 1. payment/models.py - SIZNING MODELINGIZ (YAXSHI!)
# ============================================
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class TimeStampedModel(models.Model):
    """Abstract base model with created/updated timestamps"""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True


class PaymentTransaction(TimeStampedModel):
    """Tracks external payment transactions for tariff purchases."""
    
    PROVIDER_CHOICES = [
        ("payme", _("Payme")),
        ("click", _("Click")),
    ]
    
    STATUS_CHOICES = [
        ("created", _("Created")),
        ("pending", _("Pending")),
        ("paid", _("Paid")),
        ("failed", _("Failed")),
        ("cancelled", _("Cancelled"))
    ]
    # ORDER ID - Payme uchun
    order_id = models.BigAutoField(
        primary_key=True,
        verbose_name=_("Order ID"),
    )
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="payment_transactions",
        verbose_name=_("User"),
    )
    
    tariff = models.ForeignKey(
        "tariffs.Tariff",
        on_delete=models.PROTECT,
        related_name="payment_transactions",
        verbose_name=_("Tariff"),
    )
    
    amount = models.PositiveBigIntegerField(
        verbose_name=_("Amount (tiyin)")
    )
    
    provider = models.CharField(
        max_length=50,
        choices=PROVIDER_CHOICES,
        default="payme",
        verbose_name=_("Provider"),
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="created",
        verbose_name=_("Status"),
    )
    
    provider_invoice_id = models.CharField(
        max_length=128,
        blank=True,
        null=True,
        db_index=True,
        verbose_name=_("Provider Invoice ID"),
    )
    
    class Meta:
        verbose_name = _("Payment Transaction")
        verbose_name_plural = _("Payment Transactions")
        ordering = ("-created_at",)
    
    def __str__(self):
        return f"{self.user} | {self.tariff} | {self.amount} | {self.provider} | {self.status}"

