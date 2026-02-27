# ============================================
# dashboard/models.py
# Proxy model - faqat admin menu uchun
# ============================================

from django.db import models


class DashboardView(models.Model):
    """
    Bu model faqat admin menu da ko'rinish uchun
    Database ga table yaratmaydi
    """
    
    class Meta:
        managed = False  # Database table yaratmaydi
        verbose_name = 'Dashboard'
        verbose_name_plural = 'Dashboard'
        
        # Permission
        permissions = [
            ('view_dashboard', 'Dashboard ni ko\'rish'),
        ]