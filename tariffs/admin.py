# ============================================
# tariffs/admin.py - COMPLETE FIX
# ============================================

from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from datetime import timedelta
from tariffs.models import Tariff, ClientTariff


@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
    """Tariff Admin"""
    
    list_display = (
        'id',
        'name',
        'price',
        'duration_days',
        'is_active',
        'status_badge',
    )
    
    list_filter = ('is_active',)
    search_fields = ('name',)
    ordering = ('price',)
    
    def status_badge(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="color: green;">{text}</span>',
                text='✓ ACTIVE'
            )
        return format_html(
            '<span style="color: red;">{text}</span>',
            text='✗ INACTIVE'
        )
    status_badge.short_description = 'Status'


@admin.register(ClientTariff)
class ClientTariffAdmin(admin.ModelAdmin):
    """Client Tariff Admin - WITH AUTO-EXTEND ON ADD"""
    
    list_display = (
        'id',
        'user',
        'tariff',
        'status_badge',
        'expires_at',
        'time_info',
        'created_at',
    )
    
    list_filter = ('status', 'tariff')
    search_fields = ('user__phone_number', 'user__first_name', 'tariff__name')
    ordering = ('-created_at',)
    readonly_fields = ['created_at', 'expires_at']
    
    def status_badge(self, obj):
        now = timezone.now()
        
        if obj.status == 'active':
            if obj.expires_at and obj.expires_at <= now:
                return format_html(
                    '<span style="color: red; font-weight: bold;">{text}</span>',
                    text='⚠️ EXPIRED'
                )
            else:
                return format_html(
                    '<span style="color: green; font-weight: bold;">{text}</span>',
                    text='✅ ACTIVE'
                )
        elif obj.status == 'expired':
            return format_html(
                '<span style="color: orange; font-weight: bold;">{text}</span>',
                text='⏰ EXPIRED'
            )
        else:
            return format_html(
                '<span style="color: red; font-weight: bold;">{text}</span>',
                text='❌ CANCELLED'
            )
    status_badge.short_description = 'Status'
    
    def time_info(self, obj):
        if not obj.expires_at:
            return "—"
        
        now = timezone.now()
        
        if obj.expires_at <= now:
            delta = now - obj.expires_at
            days = delta.days
            hours = delta.seconds // 3600
            text = f'Tugagan: {days} kun {hours} soat oldin'
            return format_html(
                '<span style="color: red;">{text}</span>',
                text=text
            )
        else:
            delta = obj.expires_at - now
            days = delta.days
            hours = delta.seconds // 3600
            
            if days <= 3:
                color = 'orange'
            else:
                color = 'green'
            
            text = f'Qolgan: {days} kun {hours} soat'
            return format_html(
                '<span style="color: {color};">{text}</span>',
                color=color,
                text=text
            )
    time_info.short_description = 'Vaqt'
    
    # ==========================================
    # ✅ CRITICAL: OVERRIDE save_model
    # ==========================================
    
    def save_model(self, request, obj, form, change):
        """
        Custom save logic to prevent duplicate subscriptions
        
        When adding NEW subscription:
        - Check if user already has active subscription
        - If YES → Extend existing subscription
        - If NO → Create new subscription
        
        When editing EXISTING subscription:
        - Save normally
        """
        
        # Only check when ADDING (not editing)
        if not change:  # New object
            print(f"\n🔵 Admin is adding new subscription for: {obj.user}")
            
            # Check if user already has active subscription
            existing = ClientTariff.objects.filter(
                user=obj.user,
                status='active'
            ).exclude(pk=obj.pk).first()
            
            if existing:
                print(f"⚠️ User already has subscription ID: {existing.id}")
                print(f"   Current expires: {existing.expires_at}")
                
                # ✅ EXTEND existing instead of creating new
                existing.expires_at += timedelta(days=obj.tariff.duration_days)
                existing.status = 'active'
                existing.save()
                
                print(f"✅ Extended to: {existing.expires_at}")
                
                # Show success message
                self.message_user(
                    request,
                    f'✅ User allaqachon obunaga ega! '
                    f'Mavjud obuna (ID: {existing.id}) {obj.tariff.duration_days} kun uzaytirildi. '
                    f'Yangi muddat: {existing.expires_at.strftime("%d.%m.%Y %H:%M")}',
                    level='SUCCESS'
                )
                
                # ❌ DON'T save new subscription
                return
            
            else:
                print(f"✅ No existing subscription - creating new")
        
        # Normal save (editing existing OR creating first subscription)
        super().save_model(request, obj, form, change)
        
        if not change:
            print(f"✅ New subscription created: ID {obj.id}, expires: {obj.expires_at}")
    
    # ==========================================
    # ACTIONS
    # ==========================================
    
    actions = [
        'extend_subscription',
        'mark_as_expired',
        'mark_as_active'
    ]
    
    @admin.action(description='➕ Obunani uzaytirish (tarif muddati)')
    def extend_subscription(self, request, queryset):
        """Extend subscription by tariff duration"""
        extended_count = 0
        
        for subscription in queryset:
            old_expires = subscription.expires_at
            
            # Extend
            subscription.expires_at += timedelta(days=subscription.tariff.duration_days)
            subscription.status = 'active'
            subscription.save()
            
            extended_count += 1
            
            print(f"✅ Extended ID {subscription.id}: {old_expires} → {subscription.expires_at}")
        
        self.message_user(
            request,
            f'✅ {extended_count} ta obuna uzaytirildi!'
        )
    
    @admin.action(description='❌ Expired qilish')
    def mark_as_expired(self, request, queryset):
        """Mark as expired"""
        updated = queryset.update(status='expired')
        self.message_user(request, f'❌ {updated} ta obuna expired qilindi.')
    
    @admin.action(description='✅ Active qilish')
    def mark_as_active(self, request, queryset):
        """Mark as active"""
        updated = queryset.update(status='active')
        self.message_user(request, f'✅ {updated} ta obuna active qilindi.')