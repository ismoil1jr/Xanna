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
    """
    💰 To'lovlar Admin Panel
    
    ✅ Professional ko'rinish
    ✅ Statistika (bugungi, haftalik, oylik)
    ✅ Status ranglar bilan
    ✅ Provider bo'yicha filter
    """
    
    # ==========================================
    # LIST DISPLAY - Jadval ustunlari
    # ==========================================
    list_display = (
        'id',
        'user_display',
        'tariff_display',
        'amount_display',
        'provider_display',
        'status_badge',
        'invoice_display',
        'created_at_display',
    )
    
    list_display_links = ('id',)
    
    # ==========================================
    # LIST FILTER - Filtrlar
    # ==========================================
    list_filter = (
        'status',
        'provider',
        ('created_at', admin.DateFieldListFilter),
    )
    
    # ==========================================
    # SEARCH - Qidiruv
    # ==========================================
    search_fields = (
        'id',
        'user__phone_number',
        'user__first_name',
        'user__last_name',
        'tariff__name',
        'provider_invoice_id',
    )
    
    # ==========================================
    # ORDERING - Tartiblash
    # ==========================================
    ordering = ('-created_at',)
    
    # ==========================================
    # READONLY FIELDS
    # ==========================================
    readonly_fields = (
        'id',
        'created_at',
        'updated_at',
        'provider_invoice_id',
    )
    
    # ==========================================
    # FIELDSETS - Tahrirlash sahifasi
    # ==========================================
    fieldsets = (
        ('👤 Foydalanuvchi', {
            'fields': ('user', 'tariff'),
        }),
        ('💰 To\'lov ma\'lumotlari', {
            'fields': ('amount', 'provider', 'status'),
        }),
        ('🔗 Tranzaksiya', {
            'fields': ('provider_invoice_id',),
            'classes': ('collapse',),
        }),
        ('📅 Vaqt', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    
    # ==========================================
    # PAGINATION
    # ==========================================
    list_per_page = 30
    
    # ==========================================
    # DISPLAY METHODS
    # ==========================================
    
    def user_display(self, obj):
        """👤 Foydalanuvchi"""
        if obj.user:
            full_name = obj.user.get_full_name() if hasattr(obj.user, 'get_full_name') else ''
            phone = obj.user.phone_number
            if full_name:
                return format_html(
                    '<strong>{}</strong><br>'
                    '<small style="color: #666;">{}</small>',
                    full_name, phone
                )
            return phone
        return '—'
    user_display.short_description = '👤 Foydalanuvchi'
    
    def tariff_display(self, obj):
        """📦 Tarif"""
        if obj.tariff:
            return format_html(
                '<span style="color: #007bff; font-weight: bold;">{}</span><br>'
                '<small style="color: #666;">{} kun</small>',
                obj.tariff.name,
                obj.tariff.duration_days
            )
        return '—'
    tariff_display.short_description = '📦 Tarif'
    
    def amount_display(self, obj):
        """💰 Summa"""
        # obj.amount ni to'g'ridan-to'g'ri float ga o'tkazish
        amount = float(obj.amount)
        return format_html(
            '<span style="color: #28a745; font-weight: bold; font-size: 14px;">'
            '{:,.0f} so\'m</span>',
            amount  # Bu yerda float yoki Decimal ishlatamiz
        )
    amount_display.short_description = '💰 Summa'
    amount_display.admin_order_field = 'amount'
    
    def provider_display(self, obj):
        """🏦 To'lov tizimi"""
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
        
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; '
            'border-radius: 15px; font-weight: bold; font-size: 11px;">'
            '{} {}</span>',
            color, icon, obj.provider.upper()
        )
    provider_display.short_description = '🏦 Tizim'
    
    def status_badge(self, obj):
        """📊 Status"""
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
            '<span style="background: {}; color: {}; padding: 4px 12px; '
            'border-radius: 15px; font-weight: bold; font-size: 11px; '
            'white-space: nowrap;">{}</span>',
            bg_color, text_color, text
        )
    status_badge.short_description = '📊 Status'
    status_badge.admin_order_field = 'status'
    
    def invoice_display(self, obj):
        """🔗 Invoice ID"""
        if obj.provider_invoice_id:
            short_id = obj.provider_invoice_id[:12] + '...' if len(obj.provider_invoice_id) > 12 else obj.provider_invoice_id
            return format_html(
                '<code style="background: #f8f9fa; padding: 2px 6px; '
                'border-radius: 4px; font-size: 11px;">{}</code>',
                short_id
            )
        return format_html('<span style="color: #999;">—</span>')
    invoice_display.short_description = '🔗 Invoice'
    
    def created_at_display(self, obj):
        """📅 Sana"""
        return format_html(
            '<span style="white-space: nowrap;">{}</span><br>'
            '<small style="color: #666;">{}</small>',
            obj.created_at.strftime('%d.%m.%Y'),
            obj.created_at.strftime('%H:%M')
        )
    created_at_display.short_description = '📅 Sana'
    created_at_display.admin_order_field = 'created_at'
    
    # ==========================================
    # CHANGELIST VIEW - STATISTIKA
    # ==========================================
    
    def changelist_view(self, request, extra_context=None):
        """Statistika bilan ro'yxat"""
        
        # Vaqt oralig'lari
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=now.weekday())
        month_start = today_start.replace(day=1)
        
        # Faqat PAID to'lovlar
        paid_payments = PaymentTransaction.objects.filter(status='paid')
        
        # Bugungi
        today_stats = paid_payments.filter(
            updated_at__gte=today_start
        ).aggregate(total=Sum('amount'), count=Count('id'))
        
        # Haftalik
        week_stats = paid_payments.filter(
            updated_at__gte=week_start
        ).aggregate(total=Sum('amount'), count=Count('id'))
        
        # Oylik
        month_stats = paid_payments.filter(
            updated_at__gte=month_start
        ).aggregate(total=Sum('amount'), count=Count('id'))
        
        # Jami
        all_stats = paid_payments.aggregate(total=Sum('amount'), count=Count('id'))
        
        # Pending
        pending_stats = PaymentTransaction.objects.filter(
            status='pending'
        ).aggregate(total=Sum('amount'), count=Count('id'))
        
        # Provider bo'yicha (oylik)
        payme_stats = paid_payments.filter(
            provider='payme', updated_at__gte=month_start
        ).aggregate(total=Sum('amount'), count=Count('id'))
        
        click_stats = paid_payments.filter(
            provider='click', updated_at__gte=month_start
        ).aggregate(total=Sum('amount'), count=Count('id'))
        
        extra_context = extra_context or {}
        extra_context['payment_stats'] = {
            'today': {
                'total': today_stats['total'] or 0,
                'count': today_stats['count'] or 0,
            },
            'week': {
                'total': week_stats['total'] or 0,
                'count': week_stats['count'] or 0,
            },
            'month': {
                'total': month_stats['total'] or 0,
                'count': month_stats['count'] or 0,
            },
            'all': {
                'total': all_stats['total'] or 0,
                'count': all_stats['count'] or 0,
            },
            'pending': {
                'total': pending_stats['total'] or 0,
                'count': pending_stats['count'] or 0,
            },
            'payme': {
                'total': payme_stats['total'] or 0,
                'count': payme_stats['count'] or 0,
            },
            'click': {
                'total': click_stats['total'] or 0,
                'count': click_stats['count'] or 0,
            },
        }
        
        return super().changelist_view(request, extra_context)
    
    # ==========================================
    # ACTIONS - Tezkor amallar
    # ==========================================
    actions = ['mark_as_paid', 'mark_as_cancelled']
    
    @admin.action(description='✅ Tanlangan to\'lovlarni TO\'LANGAN deb belgilash')
    def mark_as_paid(self, request, queryset):
        """Pending to'lovlarni paid qilish"""
        count = queryset.filter(status='pending').update(
            status='paid',
            updated_at=timezone.now()
        )
        self.message_user(
            request, 
            f'✅ {count} ta to\'lov muvaffaqiyatli to\'langan deb belgilandi.'
        )
    
    @admin.action(description='🚫 Tanlangan to\'lovlarni BEKOR QILISH')
    def mark_as_cancelled(self, request, queryset):
        """To'lovlarni bekor qilish"""
        count = queryset.exclude(status='paid').update(
            status='cancelled',
            updated_at=timezone.now()
        )
        self.message_user(
            request, 
            f'🚫 {count} ta to\'lov bekor qilindi.'
        )
    
    # ==========================================
    # PERMISSIONS
    # ==========================================
    
    def has_delete_permission(self, request, obj=None):
        """Paid to'lovlarni o'chirishga ruxsat yo'q"""
        if obj and obj.status == 'paid':
            return False
        return super().has_delete_permission(request, obj)