# ============================================
# referrals/models.py - UPDATED WITH SUBSCRIPTIONS
# ============================================

from django.db import models
from django.conf import settings
import uuid


class Blogger(models.Model):
    """
    Blogger - Har bir blogger uchun unique link
    """
    
    name = models.CharField(
        max_length=200,
        verbose_name='Blogger nomi',
        help_text='Masalan: Aziza, Shaxlo, Blogger1'
    )
    
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Referral kod',
        help_text='Unique kod (auto-generate)'
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name='Faol'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Yaratilgan sana'
    )
    
    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name='Izohlar',
        help_text='Telegram username, Instagram, phone, etc.'
    )
    
    class Meta:
        verbose_name = 'Blogger'
        verbose_name_plural = 'Bloggers'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
    def save(self, *args, **kwargs):
        if not self.code:
            self.code = self.generate_unique_code()
        super().save(*args, **kwargs)
    
    def generate_unique_code(self):
        """Generate unique referral code"""
        base = self.name.upper().replace(' ', '_')[:10]
        suffix = str(uuid.uuid4())[:4].upper()
        code = f"{base}_{suffix}"
        
        while Blogger.objects.filter(code=code).exists():
            suffix = str(uuid.uuid4())[:4].upper()
            code = f"{base}_{suffix}"
        
        return code
    
    @property
    def referral_link(self):
        """Generate full referral link - DYNAMIC"""
        from django.conf import settings
        
        # Use DEBUG mode to determine URL
        if settings.DEBUG:
            base_url = 'http://127.0.0.1:8000'
        else:
            base_url = 'https://xannaofficial.uz'
        
        return f"{base_url}/register/?ref={self.code}"
    
    @property
    def total_clicks(self):
        """Total link clicks"""
        return self.clicks.count()
    
    @property
    def total_registrations(self):
        """Total user registrations"""
        from users.models import User
        return User.objects.filter(referred_by=self.code).count()
    
    @property
    def total_subscriptions(self):
        """Total active subscriptions from referred users"""
        from users.models import User
        from tariffs.models import ClientTariff
        from django.utils import timezone
        
        # Get users referred by this blogger
        referred_users = User.objects.filter(referred_by=self.code)
        
        # Count active subscriptions
        now = timezone.now()
        active_count = 0
        
        for user in referred_users:
            has_active = ClientTariff.objects.filter(
                user=user,
                expires_at__gt=now
            ).exists()
            
            if has_active:
                # Check is_active() method
                tariff = ClientTariff.objects.filter(
                    user=user,
                    expires_at__gt=now
                ).first()
                
                if tariff and tariff.is_active():
                    active_count += 1
        
        return active_count
    
    @property
    def conversion_rate(self):
        """Click to registration conversion rate"""
        clicks = self.total_clicks
        if clicks == 0:
            return 0
        regs = self.total_registrations
        return round((regs / clicks) * 100, 1)
    
    @property
    def subscription_rate(self):
        """Registration to subscription conversion rate"""
        regs = self.total_registrations
        if regs == 0:
            return 0
        subs = self.total_subscriptions
        return round((subs / regs) * 100, 1)


class ReferralClick(models.Model):
    """
    Track every click on referral link
    """
    
    blogger = models.ForeignKey(
        Blogger,
        on_delete=models.CASCADE,
        related_name='clicks',
        verbose_name='Blogger'
    )
    
    ip_address = models.GenericIPAddressField(
        verbose_name='IP Address',
        null=True,
        blank=True
    )
    
    user_agent = models.TextField(
        blank=True,
        null=True,
        verbose_name='User Agent'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Click vaqti'
    )
    
    converted = models.BooleanField(
        default=False,
        verbose_name='Register bo\'ldi'
    )
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='referral_clicks',
        verbose_name='Foydalanuvchi'
    )
    
    class Meta:
        verbose_name = 'Referral Click'
        verbose_name_plural = 'Referral Clicks'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.blogger.code} - {self.created_at.strftime('%d.%m.%Y %H:%M')}"