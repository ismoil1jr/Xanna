# payment/admin.py
from django.contrib import admin
from django.utils.html import format_html
from .models import PaymentTransaction


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user_display',
        'tariff_display',
        'amount_display',
        'provider',
        'status_badge',
        'created_at_display',
    )
    
    list_filter = (
        'status',
        'provider',
        'created_at',
    )
    
    search_fields = (
        'user__phone_number',
        'user__first_name',
        'tariff__name',
        'provider_invoice_id',
    )
    
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
    
    def user_display(self, obj):
        full_name = obj.user.get_full_name() if hasattr(obj.user, 'get_full_name') else obj.user.phone_number
        return f"{full_name} ({obj.user.phone_number})"
    user_display.short_description = 'User'
    
    def tariff_display(self, obj):
        return f"{obj.tariff.name} ({obj.tariff.duration_days} kun)"
    tariff_display.short_description = 'Tariff'
    
    def amount_display(self, obj):
        # Tiyin -> So'm
        amount_sum = obj.amount / 100
        # Avval format qilish, keyin format_html
        formatted = f'{amount_sum:,.0f} so\'m'
        return format_html('<strong>{}</strong>', formatted)
    amount_display.short_description = 'Summa'
    
    def status_badge(self, obj):
        colors = {
            'created': 'blue',
            'pending': 'orange',
            'paid': 'green',
            'failed': 'red',
            'cancelled': 'red'
        }
        
        icons = {
            'created': '🆕',
            'pending': '⏳',
            'paid': '✅',
            'failed': '❌',
            'cancelled': '❌'
        }
        
        color = colors.get(obj.status, 'gray')
        icon = icons.get(obj.status, '❓')
        status_text = obj.status.upper()
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} {}</span>',
            color, icon, status_text
        )
    status_badge.short_description = 'Status'
    
    def created_at_display(self, obj):
        return obj.created_at.strftime('%d.%m.%Y %H:%M')
    created_at_display.short_description = 'Yaratilgan'


# # ============================================
# # payments/admin.py - PROFESSIONAL ADMIN PANEL
# # ============================================
# from django.contrib import admin
# from django.utils.html import format_html
# from django.utils import timezone
# from django.db.models import Sum, Count, Q
# from datetime import timedelta
# from .models import PaymentTransaction

# @admin.register(PaymentTransaction)
# class PaymentAdmin(admin.ModelAdmin):
#     """
#     To'lovlar Admin Panel
    
#     ✅ To'langan summa hisobi (haftalik, oylik)
#     ✅ Status ranglar bilan
#     ✅ Provider bo'yicha filter
#     ✅ Professional ko'rinish
#     """
    
#     # ==========================================
#     # LIST DISPLAY - Jadval ustunlari
#     # ==========================================
#     list_display = (
#         'order_id',
#         'user_display',
#         'tariff_display',
#         'amount_display',
#         'provider_display',
#         'status_display',
#         'created_at_display',
#     )
    
#     list_display_links = ('order_id',)
    
#     # ==========================================
#     # LIST FILTER - Filtrlar
#     # ==========================================
#     list_filter = (
#         'status',
#         'provider',
#         ('created_at', admin.DateFieldListFilter),
#     )
    
#     # ==========================================
#     # SEARCH - Qidiruv
#     # ==========================================
#     search_fields = (
#         'order_id',
#         'user__phone_number',
#         'user__first_name',
#         'user__last_name',
#     )
    
#     # ==========================================
#     # ORDERING - Tartiblash
#     # ==========================================
#     ordering = ('-created_at',)
    
#     # ==========================================
#     # READONLY FIELDS
#     # ==========================================
#     readonly_fields = (
#         'order_id',
#         'created_at',
#         'completed_at',
#     )
    
#     # ==========================================
#     # FIELDSETS
#     # ==========================================
#     fieldsets = (
#         ('📋 Asosiy ma\'lumotlar', {
#             'fields': (
#                 'order_id',
#                 'user',
#                 'tariff',
#             ),
#         }),
#         ('💰 To\'lov', {
#             'fields': (
#                 'amount',
#                 'provider',
#                 'status',
#             ),
#         }),
#         ('📅 Vaqt', {
#             'fields': (
#                 'created_at',
#                 'completed_at',
#             ),
#         }),
#         ('🔧 Qo\'shimcha', {
#             'fields': (
#                 'transaction_id',
#             ),
#             'classes': ('collapse',),
#         }),
#     )
    
#     # ==========================================
#     # PAGINATION
#     # ==========================================
#     list_per_page = 25
    
#     # ==========================================
#     # DISPLAY METHODS
#     # ==========================================
    
#     def user_display(self, obj):
#         """User ma'lumotlari"""
#         return format_html(
#             '<strong>{}</strong><br>'
#             '<small style="color: #666;">{}</small>',
#             obj.user.get_full_name(),
#             obj.user.phone_number
#         )
#     user_display.short_description = '👤 Foydalanuvchi'
    
#     def tariff_display(self, obj):
#         """Tarif nomi"""
#         if obj.tariff:
#             return format_html(
#                 '<span style="color: #007bff; font-weight: bold;">{}</span>',
#                 obj.tariff.name
#             )
#         return '—'
#     tariff_display.short_description = '📦 Tarif'
    
#     def amount_display(self, obj):
#         """Summa (chiroyli)"""
#         return format_html(
#             '<span style="color: #28a745; font-weight: bold;">{:,.0f} so\'m</span>',
#             obj.amount
#         )
#     amount_display.short_description = '💰 Summa'
#     amount_display.admin_order_field = 'amount'
    
#     def provider_display(self, obj):
#         """To'lov tizimi"""
#         colors = {
#             'payme': '#00CDCD',
#             'click': '#00A1E4',
#         }
#         color = colors.get(obj.provider, '#666')
        
#         return format_html(
#             '<span style="background: {}; color: white; padding: 3px 10px; '
#             'border-radius: 12px; font-weight: bold; font-size: 11px;">{}</span>',
#             color,
#             obj.provider.upper()
#         )
#     provider_display.short_description = '🏦 Tizim'
    
#     def status_display(self, obj):
#         """Status (ranglar bilan)"""
#         status_config = {
#             'pending': ('⏳ Kutilmoqda', '#ffc107', '#000'),
#             'completed': ('✅ To\'langan', '#28a745', '#fff'),
#             'failed': ('❌ Muvaffaqiyatsiz', '#dc3545', '#fff'),
#             'cancelled': ('🚫 Bekor qilingan', '#6c757d', '#fff'),
#         }
        
#         config = status_config.get(obj.status, ('❓', '#999', '#fff'))
#         text, bg_color, text_color = config
        
#         return format_html(
#             '<span style="background: {}; color: {}; padding: 4px 12px; '
#             'border-radius: 12px; font-weight: bold; font-size: 11px;">{}</span>',
#             bg_color, text_color, text
#         )
#     status_display.short_description = '📊 Status'
#     status_display.admin_order_field = 'status'
    
#     def created_at_display(self, obj):
#         """Yaratilgan sana"""
#         return format_html(
#             '{}<br><small style="color: #666;">{}</small>',
#             obj.created_at.strftime('%d.%m.%Y'),
#             obj.created_at.strftime('%H:%M')
#         )
#     created_at_display.short_description = '📅 Sana'
#     created_at_display.admin_order_field = 'created_at'
    
#     # ==========================================
#     # CHANGELIST VIEW - STATISTIKA
#     # ==========================================
    
#     def changelist_view(self, request, extra_context=None):
#         """
#         Ro'yxat sahifasida statistika ko'rsatish
        
#         - Bugungi to'lovlar
#         - Haftalik to'lovlar
#         - Oylik to'lovlar
#         - Jami to'lovlar
#         """
#         # Vaqt oralig'lari
#         now = timezone.now()
#         today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
#         week_start = today_start - timedelta(days=now.weekday())
#         month_start = today_start.replace(day=1)
        
#         # Faqat COMPLETED to'lovlar
#         completed_payments = PaymentTransaction.objects.filter(status='completed')
        
#         # ==========================================
#         # BUGUNGI STATISTIKA
#         # ==========================================
#         today_stats = completed_payments.filter(
#             completed_at__gte=today_start
#         ).aggregate(
#             total=Sum('amount'),
#             count=Count('id')
#         )
        
#         # ==========================================
#         # HAFTALIK STATISTIKA
#         # ==========================================
#         week_stats = completed_payments.filter(
#             completed_at__gte=week_start
#         ).aggregate(
#             total=Sum('amount'),
#             count=Count('id')
#         )
        
#         # ==========================================
#         # OYLIK STATISTIKA
#         # ==========================================
#         month_stats = completed_payments.filter(
#             completed_at__gte=month_start
#         ).aggregate(
#             total=Sum('amount'),
#             count=Count('id')
#         )
        
#         # ==========================================
#         # JAMI STATISTIKA
#         # ==========================================
#         all_stats = completed_payments.aggregate(
#             total=Sum('amount'),
#             count=Count('id')
#         )
        
#         # ==========================================
#         # PROVIDER BO'YICHA
#         # ==========================================
#         payme_stats = completed_payments.filter(
#             provider='payme',
#             completed_at__gte=month_start
#         ).aggregate(
#             total=Sum('amount'),
#             count=Count('id')
#         )
        
#         click_stats = completed_payments.filter(
#             provider='click',
#             completed_at__gte=month_start
#         ).aggregate(
#             total=Sum('amount'),
#             count=Count('id')
#         )
        
#         # ==========================================
#         # PENDING TO'LOVLAR
#         # ==========================================
#         pending_stats = PaymentTransaction.objects.filter(
#             status='pending'
#         ).aggregate(
#             total=Sum('amount'),
#             count=Count('id')
#         )
        
#         # Context ga qo'shish
#         extra_context = extra_context or {}
#         extra_context['payment_stats'] = {
#             'today': {
#                 'total': today_stats['total'] or 0,
#                 'count': today_stats['count'] or 0,
#             },
#             'week': {
#                 'total': week_stats['total'] or 0,
#                 'count': week_stats['count'] or 0,
#             },
#             'month': {
#                 'total': month_stats['total'] or 0,
#                 'count': month_stats['count'] or 0,
#             },
#             'all': {
#                 'total': all_stats['total'] or 0,
#                 'count': all_stats['count'] or 0,
#             },
#             'payme': {
#                 'total': payme_stats['total'] or 0,
#                 'count': payme_stats['count'] or 0,
#             },
#             'click': {
#                 'total': click_stats['total'] or 0,
#                 'count': click_stats['count'] or 0,
#             },
#             'pending': {
#                 'total': pending_stats['total'] or 0,
#                 'count': pending_stats['count'] or 0,
#             },
#         }
        
#         return super().changelist_view(request, extra_context)
    
#     # ==========================================
#     # CUSTOM ADMIN TEMPLATE
#     # ==========================================
#     change_list_template = 'admin/payments/payment/change_list.html'
    
#     # ==========================================
#     # ACTIONS
#     # ==========================================
#     actions = ['mark_as_completed', 'mark_as_failed']
    
#     @admin.action(description='✅ Tanlangan to\'lovlarni TO\'LANGAN deb belgilash')
#     def mark_as_completed(self, request, queryset):
#         """To'lovlarni completed qilish"""
#         count = queryset.filter(status='pending').update(
#             status='completed',
#             completed_at=timezone.now()
#         )
#         self.message_user(request, f'✅ {count} ta to\'lov to\'langan deb belgilandi.')
    
#     @admin.action(description='❌ Tanlangan to\'lovlarni MUVAFFAQIYATSIZ deb belgilash')
#     def mark_as_failed(self, request, queryset):
#         """To'lovlarni failed qilish"""
#         count = queryset.filter(status='pending').update(status='failed')
#         self.message_user(request, f'❌ {count} ta to\'lov muvaffaqiyatsiz deb belgilandi.')         