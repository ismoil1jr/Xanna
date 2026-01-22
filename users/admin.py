# ============================================
# users/admin.py - PROFESSIONAL ADMIN PANEL
# ============================================
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.utils import timezone
from .models import User
from tariffs.models import ClientTariff


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    User Admin Panel
    
    ✅ Profil rasm preview
    ✅ Obuna holati (ranglar bilan)
    ✅ Emoji statuslar
    ✅ Bulk actions
    """
    
    # ==========================================
    # LIST DISPLAY - Jadval ustunlari
    # ==========================================
    list_display = (
        'profile_image_small',
        'phone_number',
        'full_name_display',
        'email',
        'subscription_status_display',
        'active_status_display',
        'staff_status_display',
        'date_joined_display',
    )
    
    list_display_links = ('phone_number', 'full_name_display')
    
    # ==========================================
    # LIST FILTER - Filtrlar
    # ==========================================
    list_filter = (
        'is_active',
        'is_staff',
        'is_superuser',
        'gender',
        'language',
        ('date_joined', admin.DateFieldListFilter),
    )
    
    # ==========================================
    # SEARCH - Qidiruv
    # ==========================================
    search_fields = (
        'phone_number',
        'email',
        'first_name',
        'last_name',
    )
    
    # ==========================================
    # ORDERING - Tartiblash
    # ==========================================
    ordering = ('-date_joined',)
    
    # ==========================================
    # READONLY FIELDS
    # ==========================================
    readonly_fields = (
        'date_joined',
        'last_login',
        'profile_image_preview',
        'subscription_detail_display',
    )
    
    # ==========================================
    # FIELDSETS - Tahrirlash sahifasi
    # ==========================================
    fieldsets = (
        ('👤 Asosiy ma\'lumotlar', {
            'fields': (
                'phone_number',
                'email',
                'password',
            ),
        }),
        ('📝 Shaxsiy ma\'lumotlar', {
            'fields': (
                'first_name',
                'last_name',
                'gender',
                'birth_date',
                'language',
            ),
        }),
        ('🖼️ Profil rasmi', {
            'fields': (
                'profile_image',
                'profile_image_preview',
            ),
        }),
        ('✅ Status va ruxsatlar', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
            ),
        }),
        ('👥 Guruhlar', {
            'fields': (
                'groups',
                'user_permissions',
            ),
            'classes': ('collapse',),
        }),
        ('📅 Vaqt', {
            'fields': (
                'date_joined',
                'last_login',
            ),
        }),
        ('💳 Obuna', {
            'fields': (
                'subscription_detail_display',
            ),
        }),
    )
    
    # ==========================================
    # ADD FIELDSETS - Yangi user qo'shish
    # ==========================================
    add_fieldsets = (
        ('👤 Asosiy', {
            'classes': ('wide',),
            'fields': (
                'phone_number',
                'first_name',
                'last_name',
                'password1',
                'password2',
            ),
        }),
    )
    
    # ==========================================
    # PAGINATION
    # ==========================================
    list_per_page = 25
    
    # ==========================================
    # PROFILE IMAGE DISPLAYS
    # ==========================================
    
    def profile_image_small(self, obj):
        """Jadvalda kichik profil rasm"""
        if obj.profile_image:
            return format_html(
                '<img src="{}" width="40" height="40" '
                'style="border-radius: 50%; object-fit: cover; '
                'border: 2px solid #ddd;" />',
                obj.profile_image.url
            )
        # Default avatar
        return format_html(
            '<div style="width: 40px; height: 40px; '
            'background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
            'border-radius: 50%; display: flex; align-items: center; '
            'justify-content: center; color: white; font-weight: bold; '
            'font-size: 14px;">{}</div>',
            obj.first_name[0].upper() if obj.first_name else '?'
        )
    profile_image_small.short_description = '📷'
    
    def profile_image_preview(self, obj):
        """Tahrirlash sahifasida katta rasm"""
        if obj.profile_image:
            return format_html(
                '<img src="{}" width="150" height="150" '
                'style="border-radius: 10px; object-fit: cover; '
                'box-shadow: 0 4px 12px rgba(0,0,0,0.15);" />',
                obj.profile_image.url
            )
        return format_html(
            '<div style="width: 150px; height: 150px; '
            'background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
            'border-radius: 10px; display: flex; align-items: center; '
            'justify-content: center; color: white; font-size: 48px; '
            'font-weight: bold;">{}</div>',
            obj.first_name[0].upper() if obj.first_name else '?'
        )
    profile_image_preview.short_description = 'Rasm'
    
    # ==========================================
    # TEXT DISPLAYS
    # ==========================================
    
    def full_name_display(self, obj):
        """To'liq ism"""
        name = obj.get_full_name()
        if name:
            return name
        return format_html('<span style="color: #999;">—</span>')
    full_name_display.short_description = '👤 Ism'
    full_name_display.admin_order_field = 'first_name'
    
    def date_joined_display(self, obj):
        """Sana (chiroyli)"""
        return format_html(
            '{} <small style="color: #888;">{}</small>',
            obj.date_joined.strftime('%d.%m.%Y'),
            obj.date_joined.strftime('%H:%M')
        )
    date_joined_display.short_description = '📅 Sana'
    date_joined_display.admin_order_field = 'date_joined'
    
    # ==========================================
    # STATUS DISPLAYS
    # ==========================================
    
    def active_status_display(self, obj):
        """Faol/Nofaol"""
        if obj.is_active:
            return format_html(
                '<span style="color: #28a745; font-weight: bold;">✅ Faol</span>'
            )
        return format_html(
            '<span style="color: #dc3545; font-weight: bold;">🚫 Bloklangan</span>'
        )
    active_status_display.short_description = '⚡ Holat'
    active_status_display.admin_order_field = 'is_active'
    
    def staff_status_display(self, obj):
        """Admin rol"""
        if obj.is_superuser:
            return format_html(
                '<span style="color: #6f42c1; font-weight: bold;">👑 Super</span>'
            )
        elif obj.is_staff:
            return format_html(
                '<span style="color: #007bff; font-weight: bold;">🛡️ Staff</span>'
            )
        return format_html(
            '<span style="color: #6c757d;">👤 User</span>'
        )
    staff_status_display.short_description = '🔑 Rol'
    staff_status_display.admin_order_field = 'is_staff'
    
    # ==========================================
    # SUBSCRIPTION DISPLAYS
    # ==========================================
    
    def subscription_status_display(self, obj):
        """Obuna holati (qisqa)"""
        subscription = ClientTariff.objects.filter(
            user=obj,
            status='active',
            expires_at__gt=timezone.now()
        ).select_related('tariff').first()
        
        if subscription:
            days = (subscription.expires_at - timezone.now()).days
            
            if days <= 0:
                return format_html(
                    '<span style="color: #dc3545; font-weight: bold;">'
                    '🔥 Bugun!</span>'
                )
            elif days <= 3:
                return format_html(
                    '<span style="color: #fd7e14; font-weight: bold;">'
                    '⚠️ {} kun</span>',
                    days
                )
            elif days <= 7:
                return format_html(
                    '<span style="color: #ffc107; font-weight: bold;">'
                    '📅 {} kun</span>',
                    days
                )
            else:
                return format_html(
                    '<span style="color: #28a745; font-weight: bold;">'
                    '✅ {} kun</span>',
                    days
                )
        
        return format_html(
            '<span style="color: #dc3545;">❌ Yo\'q</span>'
        )
    subscription_status_display.short_description = '💳 Obuna'
    
    def subscription_detail_display(self, obj):
        """Obuna tafsilotlari (katta)"""
        subscription = ClientTariff.objects.filter(
            user=obj,
            status='active',
            expires_at__gt=timezone.now()
        ).select_related('tariff').first()
        
        if subscription:
            days = (subscription.expires_at - timezone.now()).days
            
            if days <= 3:
                color = '#dc3545'
                status_text = '⚠️ Tez orada tugaydi!'
            elif days <= 7:
                color = '#fd7e14'
                status_text = '📅 1 hafta ichida tugaydi'
            else:
                color = '#28a745'
                status_text = '✅ Faol'
            
            return format_html(
                '''
                <div style="background: #f8f9fa; padding: 15px; 
                            border-radius: 8px; border-left: 4px solid {}; 
                            max-width: 350px;">
                    <div style="margin-bottom: 10px; font-weight: bold; color: {};">
                        {}
                    </div>
                    <table style="width: 100%;">
                        <tr>
                            <td style="padding: 4px 0; color: #666;">📦 Tarif:</td>
                            <td style="padding: 4px 0; font-weight: bold;">{}</td>
                        </tr>
                        <tr>
                            <td style="padding: 4px 0; color: #666;">💰 Narx:</td>
                            <td style="padding: 4px 0;">{:,.0f} so'm</td>
                        </tr>
                        <tr>
                            <td style="padding: 4px 0; color: #666;">⏰ Tugash:</td>
                            <td style="padding: 4px 0;">{}</td>
                        </tr>
                        <tr>
                            <td style="padding: 4px 0; color: #666;">⏳ Qoldi:</td>
                            <td style="padding: 4px 0; font-weight: bold; color: {};">
                                {} kun
                            </td>
                        </tr>
                    </table>
                </div>
                ''',
                color, color, status_text,
                subscription.tariff.name,
                subscription.tariff.price,
                subscription.expires_at.strftime('%d.%m.%Y %H:%M'),
                color, days
            )
        
        return format_html(
            '''
            <div style="background: #fff3cd; padding: 15px; 
                        border-radius: 8px; border-left: 4px solid #ffc107; 
                        max-width: 350px;">
                <span style="color: #856404;">
                    ⚠️ <strong>Faol obuna yo'q</strong>
                </span>
            </div>
            '''
        )
    subscription_detail_display.short_description = 'Obuna tafsilotlari'
    
    # ==========================================
    # ACTIONS
    # ==========================================
    actions = ['activate_users', 'deactivate_users']
    
    @admin.action(description='✅ Faollashtirish')
    def activate_users(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f'✅ {count} ta user faollashtirildi.')
    
    @admin.action(description='🚫 Bloklash')
    def deactivate_users(self, request, queryset):
        count = queryset.filter(is_superuser=False).update(is_active=False)
        self.message_user(request, f'🚫 {count} ta user bloklandi.')
    
    # ==========================================
    # OPTIMIZATION
    # ==========================================
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('groups')