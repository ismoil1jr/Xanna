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
        now = timezone.now()
        
        if obj.status == 'active':
            if obj.expires_at and obj.expires_at <= now:
                return format_html(
                    '<span style="color: red; font-weight: bold;">{text}</span>',
                    text='⚠️ EXPIRED (update needed)'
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
    
    actions = ['mark_as_expired', 'mark_as_active']
    
    def mark_as_expired(self, request, queryset):
        updated = queryset.update(status='expired')
        self.message_user(request, f'{updated} ta obuna expired qilindi.')
    mark_as_expired.short_description = 'Expired qilish'
    
    def mark_as_active(self, request, queryset):
        updated = queryset.update(status='active')
        self.message_user(request, f'{updated} ta obuna active qilindi.')
    mark_as_active.short_description = 'Active qilish'