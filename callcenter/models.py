# ============================================
# callcenter/models.py - FIXED
# ============================================

from django.db import models
from django.conf import settings
from payment.models import PaymentTransaction


class CallLog(models.Model):
    """Qongiroq loglarini saqlash"""
    
    payment = models.ForeignKey(
        PaymentTransaction,
        on_delete=models.CASCADE,
        related_name='call_logs',
        verbose_name='Tolov'
    )
    
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Agent'
    )
    
    called_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Qongiroq vaqti'
    )
    
    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name='Izohlar',
        help_text='Qongiroq natijasi'
    )
    
    class Meta:
        verbose_name = 'Qongiroq Logi'
        verbose_name_plural = 'Qongiroq Loglari'
        ordering = ['-called_at']
    
    def __str__(self):
        return f"{self.payment.user.phone_number} - {self.called_at.strftime('%d.%m.%Y %H:%M')}"


# ============================================
# ✅ NO PROXY MODEL - Just permissions
# ============================================
class CallCenterPermissions(models.Model):
    """Permissions holder for Call Center"""
    
    class Meta:
        managed = False  # Don't create table
        default_permissions = ()  # No default permissions
        permissions = [
            ('view_call_center', 'Call Center korish'),
            ('mark_as_called', 'Qongiroq qilindi deb belgilash'),
        ]