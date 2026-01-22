from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from tariffs.models import Tariff, ClientTariff


@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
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
            return format_html('<span style="color: green;">✓ ACTIVE</span>')
        return format_html('<span style="color: red;">✗ INACTIVE</span>')
    status_badge.short_description = 'Status'


@admin.register(ClientTariff)
class ClientTariffAdmin(admin.ModelAdmin):
    list_display = (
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
    readonly_fields = ('created_at', 'expires_at')
    
    def status_badge(self, obj):
        """Ranglik status"""
        now = timezone.now()
        
        if obj.status == 'active':
            if obj.expires_at and obj.expires_at <= now:
                # Vaqti o'tgan lekin status aktiv
                return format_html(
                    '<span style="color: red; font-weight: bold;">⚠️ EXPIRED (update needed)</span>'
                )
            else:
                return format_html(
                    '<span style="color: green; font-weight: bold;">✅ ACTIVE</span>'
                )
        elif obj.status == 'expired':
            return format_html(
                '<span style="color: orange; font-weight: bold;">⏰ EXPIRED</span>'
            )
        else:
            return format_html(
                '<span style="color: red; font-weight: bold;">❌ CANCELLED</span>'
            )
    status_badge.short_description = 'Status'
    
    def time_info(self, obj):
        """Vaqt ma'lumoti"""
        if not obj.expires_at:
            return "—"
        
        now = timezone.now()
        
        if obj.expires_at <= now:
            # O'tgan
            delta = now - obj.expires_at
            days = delta.days
            hours = delta.seconds // 3600
            
            return format_html(
                '<span style="color: red;">Tugagan: {} kun {} soat oldin</span>',
                days, hours
            )
        else:
            # Qolgan
            delta = obj.expires_at - now
            days = delta.days
            hours = delta.seconds // 3600
            
            if days <= 3:
                color = 'orange'
            else:
                color = 'green'
            
            return format_html(
                '<span style="color: {};">Qolgan: {} kun {} soat</span>',
                color, days, hours
            )
    
    time_info.short_description = 'Vaqt'
    
    actions = ['mark_as_expired', 'mark_as_active']
    
    def mark_as_expired(self, request, queryset):
        """Tanlangan obunalarni expired qilish"""
        updated = queryset.update(status='expired')
        self.message_user(request, f'{updated} ta obuna expired qilindi.')
    mark_as_expired.short_description = 'Expired qilish'
    
    def mark_as_active(self, request, queryset):
        """Tanlangan obunalarni active qilish"""
        updated = queryset.update(status='active')
        self.message_user(request, f'{updated} ta obuna active qilindi.')
    mark_as_active.short_description = 'Active qilish'

