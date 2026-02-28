# ============================================
# referrals/admin.py - WITH SUBSCRIPTIONS
# ============================================

from django.contrib import admin
from django.utils.html import format_html
from .models import Blogger, ReferralClick


@admin.register(Blogger)
class BloggerAdmin(admin.ModelAdmin):
    """
    Blogger Admin - Link yaratish va statistika
    """
    
    list_display = (
        'id',
        'name',
        'code',
        'link_display',
        'clicks_count',
        'registrations_count',
        'subscriptions_count',  # ← NEW!
        'conversion_display',
        'is_active',
        'created_at_short',
    )
    
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'code', 'notes')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Asosiy Ma\'lumotlar', {
            'fields': ('name', 'code', 'is_active')
        }),
        ('Qo\'shimcha', {
            'fields': ('notes',)
        }),
        ('Statistika (faqat ko\'rish)', {
            'fields': ('link_preview', 'stats_preview'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('link_preview', 'stats_preview')
    
    # ========================================
    # DISPLAY METHODS
    # ========================================
    
    def link_display(self, obj):
        """Copy-able link"""
        link = obj.referral_link
        return format_html(
            '<input type="text" value="{}" '
            'style="width: 300px; padding: 4px; border: 1px solid #ddd; '
            'border-radius: 4px; font-family: monospace; font-size: 12px;" '
            'readonly onclick="this.select(); document.execCommand(\'copy\'); '
            'alert(\'Link nusxalandi!\');" />',
            link
        )
    link_display.short_description = 'Referral Link'
    
    def clicks_count(self, obj):
        """Total clicks"""
        count = obj.total_clicks
        return format_html(
            '<span style="font-weight: bold; color: #2196F3;">{}</span>',
            count
        )
    clicks_count.short_description = 'Clicklar'
    
    def registrations_count(self, obj):
        """Total registrations"""
        count = obj.total_registrations
        return format_html(
            '<span style="font-weight: bold; color: #4CAF50;">{}</span>',
            count
        )
    registrations_count.short_description = 'Ro\'yxatlar'
    
    def subscriptions_count(self, obj):
        """Total active subscriptions"""
        count = obj.total_subscriptions
        return format_html(
            '<span style="font-weight: bold; color: #FF9800;">{}</span>',
            count
        )
    subscriptions_count.short_description = 'Obunalar'
    
    def conversion_display(self, obj):
        """Conversion rate"""
        rate = obj.conversion_rate
        
        if rate >= 10:
            color = '#4CAF50'
        elif rate >= 5:
            color = '#FF9800'
        else:
            color = '#F44336'
        
        return format_html(
            '<span style="font-weight: bold; color: {};">{}%</span>',
            color, rate
        )
    conversion_display.short_description = 'Konversiya'
    
    def created_at_short(self, obj):
        """Short date"""
        return obj.created_at.strftime('%d.%m.%Y')
    created_at_short.short_description = 'Yaratilgan'
    
    # ========================================
    # READONLY FIELDS
    # ========================================
    
    def link_preview(self, obj):
        """Link preview in detail page"""
        if not obj.pk:
            return "Avval saqlang"
        
        link = obj.referral_link
        
        return format_html(
            '<div style="background: #f5f5f5; padding: 16px; border-radius: 8px; '
            'border-left: 4px solid #2196F3;">'
            '<strong>Referral Link:</strong><br>'
            '<input type="text" value="{}" '
            'style="width: 100%; padding: 8px; margin-top: 8px; '
            'font-family: monospace; font-size: 14px; border: 1px solid #ddd; '
            'border-radius: 4px;" '
            'readonly onclick="this.select(); document.execCommand(\'copy\'); '
            'alert(\'✅ Link nusxalandi!\');" />'
            '<p style="margin-top: 8px; color: #666; font-size: 12px;">'
            '💡 Click qiling va nusxalang</p>'
            '</div>',
            link
        )
    link_preview.short_description = 'Referral Link'
    
    def stats_preview(self, obj):
        """Statistics preview with subscriptions"""
        if not obj.pk:
            return "Avval saqlang"
        
        clicks = obj.total_clicks
        regs = obj.total_registrations
        subs = obj.total_subscriptions
        conv_rate = obj.conversion_rate
        sub_rate = obj.subscription_rate
        
        return format_html(
            '<div style="background: #f5f5f5; padding: 16px; border-radius: 8px;">'
            '<div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px;">'
            
            # Clicks
            '<div style="background: white; padding: 12px; border-radius: 6px; '
            'text-align: center; border-left: 4px solid #2196F3;">'
            '<div style="font-size: 12px; color: #666;">CLICKLAR</div>'
            '<div style="font-size: 24px; font-weight: bold; color: #2196F3;">{}</div>'
            '</div>'
            
            # Registrations
            '<div style="background: white; padding: 12px; border-radius: 6px; '
            'text-align: center; border-left: 4px solid #4CAF50;">'
            '<div style="font-size: 12px; color: #666;">RO\'YXATLAR</div>'
            '<div style="font-size: 24px; font-weight: bold; color: #4CAF50;">{}</div>'
            '</div>'
            
            # Subscriptions
            '<div style="background: white; padding: 12px; border-radius: 6px; '
            'text-align: center; border-left: 4px solid #FF9800;">'
            '<div style="font-size: 12px; color: #666;">OBUNALAR</div>'
            '<div style="font-size: 24px; font-weight: bold; color: #FF9800;">{}</div>'
            '</div>'
            
            # Conversion
            '<div style="background: white; padding: 12px; border-radius: 6px; '
            'text-align: center; border-left: 4px solid #9C27B0;">'
            '<div style="font-size: 12px; color: #666;">KONVERSIYA</div>'
            '<div style="font-size: 16px; font-weight: bold; color: #9C27B0;">'
            '{}% → {}%</div>'
            '<div style="font-size: 10px; color: #999;">Click→Reg→Sub</div>'
            '</div>'
            
            '</div>'
            '</div>',
            clicks, regs, subs, conv_rate, sub_rate
        )
    stats_preview.short_description = 'Statistika'
    
    # ========================================
    # ACTIONS
    # ========================================
    actions = ['activate_bloggers', 'deactivate_bloggers']
    
    @admin.action(description='✓ Faollashtirish')
    def activate_bloggers(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} ta blogger faollashtirildi.')
    
    @admin.action(description='✗ O\'chirish')
    def deactivate_bloggers(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} ta blogger o\'chirildi.')


@admin.register(ReferralClick)
class ReferralClickAdmin(admin.ModelAdmin):
    """
    Referral Click Admin
    """
    
    list_display = (
        'id',
        'blogger',
        'created_at_display',
        'ip_address',
        'converted_badge',
        'user_display',
    )
    
    list_filter = ('converted', 'blogger', 'created_at')
    search_fields = ('blogger__name', 'blogger__code', 'ip_address')
    ordering = ('-created_at',)
    
    def created_at_display(self, obj):
        return obj.created_at.strftime('%d.%m.%Y %H:%M')
    created_at_display.short_description = 'Vaqt'
    
    def converted_badge(self, obj):
        if obj.converted:
            return format_html(
                '<span style="background: #4CAF50; color: white; '
                'padding: 4px 12px; border-radius: 12px; font-size: 11px; '
                'font-weight: bold;">✓ Ro\'yxatdan o\'tdi</span>'
            )
        else:
            return format_html(
                '<span style="background: #9E9E9E; color: white; '
                'padding: 4px 12px; border-radius: 12px; font-size: 11px; '
                'font-weight: bold;">Yo\'q</span>'
            )
    converted_badge.short_description = 'Status'
    
    def user_display(self, obj):
        if obj.user:
            return obj.user.phone_number
        return '-'
    user_display.short_description = 'Foydalanuvchi'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False