# ============================================
# payment/admin.py - PROFESSIONAL ADMIN PANEL
# ============================================
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Sum, Count
from datetime import timedelta
from .models import PaymentTransaction


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    
    list_display = (
        'order_id',
        'user_display',
        'tariff_display',
        'amount_display',
        'provider_display',
        'status_badge',
        'invoice_display',
        'created_at_display',
    )
    
    list_display_links = ('order_id',)
    
    list_filter = (
        'status',
        'provider',
        ('created_at', admin.DateFieldListFilter),
    )
    
    search_fields = (
        'order_id',
        'user__phone_number',
        'user__first_name',
        'user__last_name',
        'tariff__name',
        'provider_invoice_id',
    )
    
    ordering = ('-created_at',)
    
    readonly_fields = (
        'order_id',
        'created_at',
        'updated_at',
        'provider_invoice_id',
    )
    
    fieldsets = (
        ('Foydalanuvchi', {
            'fields': ('user', 'tariff'),
        }),
        ('To\'lov ma\'lumotlari', {
            'fields': ('amount', 'provider', 'status'),
        }),
        ('Tranzaksiya', {
            'fields': ('provider_invoice_id',),
            'classes': ('collapse',),
        }),
        ('Vaqt', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    
    list_per_page = 30
    
    def user_display(self, obj):
        if obj.user:
            full_name = obj.user.get_full_name() if hasattr(obj.user, 'get_full_name') else ''
            phone = obj.user.phone_number or ''
            if full_name:
                return format_html(
                    '<strong>{name}</strong><br>'
                    '<small style="color: #666;">{phone}</small>',
                    name=full_name,
                    phone=phone
                )
            return phone
        return '—'
    user_display.short_description = 'Foydalanuvchi'
    
    def tariff_display(self, obj):
        if obj.tariff:
            return format_html(
                '<span style="color: #007bff; font-weight: bold;">{name}</span><br>'
                '<small style="color: #666;">{days} kun</small>',
                name=obj.tariff.name,
                days=obj.tariff.duration_days
            )
        return '—'
    tariff_display.short_description = 'Tarif'
    
    def amount_display(self, obj):
        som = obj.amount / 100
        formatted = f'{som:,.0f}'
        return format_html(
            '<span style="color: #28a745; font-weight: bold; font-size: 14px;">'
            '{amount} so\'m</span>',
            amount=formatted
        )
    amount_display.short_description = 'Summa'
    amount_display.admin_order_field = 'amount'
    
    def provider_display(self, obj):
        colors = {
            'payme': '#00CDCD',
            'click': '#00A1E4',
        }
        icons = {
            'payme': '💳',
            'click': '📱',
        }
        color = colors.get(obj.provider, '#666')
        icon = icons.get(obj.provider, '💰')
        provider_text = f'{icon} {obj.provider.upper()}'
        
        return format_html(
            '<span style="background: {color}; color: white; padding: 4px 12px; '
            'border-radius: 15px; font-weight: bold; font-size: 11px;">'
            '{text}</span>',
            color=color,
            text=provider_text
        )
    provider_display.short_description = 'Tizim'
    
    def status_badge(self, obj):
        status_config = {
            'created': ('🆕 Yaratildi', '#17a2b8', '#fff'),
            'pending': ('⏳ Kutilmoqda', '#ffc107', '#000'),
            'paid': ('✅ To\'langan', '#28a745', '#fff'),
            'failed': ('❌ Muvaffaqiyatsiz', '#dc3545', '#fff'),
            'cancelled': ('🚫 Bekor qilindi', '#6c757d', '#fff'),
        }
        
        config = status_config.get(obj.status, ('❓ Noma\'lum', '#999', '#fff'))
        text, bg_color, text_color = config
        
        return format_html(
            '<span style="background: {bg}; color: {color}; padding: 4px 12px; '
            'border-radius: 15px; font-weight: bold; font-size: 11px; '
            'white-space: nowrap;">{text}</span>',
            bg=bg_color,
            color=text_color,
            text=text
        )
    status_badge.short_description = 'Status'
    status_badge.admin_order_field = 'status'
    
    def invoice_display(self, obj):
        if obj.provider_invoice_id:
            short_id = obj.provider_invoice_id[:12] + '...' if len(obj.provider_invoice_id) > 12 else obj.provider_invoice_id
            return format_html(
                '<code style="background: #f8f9fa; padding: 2px 6px; '
                'border-radius: 4px; font-size: 11px;">{invoice}</code>',
                invoice=short_id
            )
        return format_html('<span style="color: #999;">{text}</span>', text='—')
    invoice_display.short_description = 'Invoice'
    
    def created_at_display(self, obj):
        date_str = obj.created_at.strftime('%d.%m.%Y')
        time_str = obj.created_at.strftime('%H:%M')
        return format_html(
            '<span style="white-space: nowrap;">{date}</span><br>'
            '<small style="color: #666;">{time}</small>',
            date=date_str,
            time=time_str
        )
    created_at_display.short_description = 'Sana'
    created_at_display.admin_order_field = 'created_at'
    
    def changelist_view(self, request, extra_context=None):
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=now.weekday())
        month_start = today_start.replace(day=1)
        
        paid_payments = PaymentTransaction.objects.filter(status='paid')
        
        today_stats = paid_payments.filter(
            updated_at__gte=today_start
        ).aggregate(total=Sum('amount'), count=Count('order_id'))
        
        week_stats = paid_payments.filter(
            updated_at__gte=week_start
        ).aggregate(total=Sum('amount'), count=Count('order_id'))
        
        month_stats = paid_payments.filter(
            updated_at__gte=month_start
        ).aggregate(total=Sum('amount'), count=Count('order_id'))
        
        all_stats = paid_payments.aggregate(total=Sum('amount'), count=Count('order_id'))
        
        pending_stats = PaymentTransaction.objects.filter(
            status='pending'
        ).aggregate(total=Sum('amount'), count=Count('order_id'))
        
        payme_stats = paid_payments.filter(
            provider='payme', updated_at__gte=month_start
        ).aggregate(total=Sum('amount'), count=Count('order_id'))
        
        click_stats = paid_payments.filter(
            provider='click', updated_at__gte=month_start
        ).aggregate(total=Sum('amount'), count=Count('order_id'))
        
        # Tiyin -> So'm (/ 100)
        def to_som(tiyin):
            if tiyin:
                return int(tiyin / 100)
            return 0
        
        extra_context = extra_context or {}
        extra_context['payment_stats'] = {
            'today': {
                'total': to_som(today_stats['total']),
                'count': today_stats['count'] or 0,
            },
            'week': {
                'total': to_som(week_stats['total']),
                'count': week_stats['count'] or 0,
            },
            'month': {
                'total': to_som(month_stats['total']),
                'count': month_stats['count'] or 0,
            },
            'all': {
                'total': to_som(all_stats['total']),
                'count': all_stats['count'] or 0,
            },
            'pending': {
                'total': to_som(pending_stats['total']),
                'count': pending_stats['count'] or 0,
            },
            'payme': {
                'total': to_som(payme_stats['total']),
                'count': payme_stats['count'] or 0,
            },
            'click': {
                'total': to_som(click_stats['total']),
                'count': click_stats['count'] or 0,
            },
        }
        
        return super().changelist_view(request, extra_context)
    
    actions = ['mark_as_paid', 'mark_as_cancelled']
    
    @admin.action(description='✅ To\'langan deb belgilash')
    def mark_as_paid(self, request, queryset):
        count = queryset.filter(status='pending').update(
            status='paid',
            updated_at=timezone.now()
        )
        self.message_user(request, f'✅ {count} ta to\'lov to\'langan deb belgilandi.')
    
    @admin.action(description='🚫 Bekor qilish')
    def mark_as_cancelled(self, request, queryset):
        count = queryset.exclude(status='paid').update(
            status='cancelled',
            updated_at=timezone.now()
        )
        self.message_user(request, f'🚫 {count} ta to\'lov bekor qilindi.')
    
    def has_delete_permission(self, request, obj=None):
        if obj and obj.status == 'paid':
            return False
        return super().has_delete_permission(request, obj)