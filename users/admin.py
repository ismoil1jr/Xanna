# ============================================
# users/admin.py - PROFESSIONAL ADMIN PANEL
# ============================================
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.utils import timezone
from .models import User, Kontent
from tariffs.models import ClientTariff


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    User Admin Panel
    """
    
    # ==========================================
    # LIST DISPLAY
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
    
    list_filter = (
        'is_active',
        'is_staff',
        'is_superuser',
        'gender',
        'language',
        ('date_joined', admin.DateFieldListFilter),
    )
    
    search_fields = (
        'phone_number',
        'email',
        'first_name',
        'last_name',
    )
    
    ordering = ('-date_joined',)
    
    readonly_fields = (
        'date_joined',
        'last_login',
        'profile_image_preview',
        'subscription_detail_display',
    )
    
    # ==========================================
    # FIELDSETS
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
    
    list_per_page = 25
    
    # ==========================================
    # PROFILE IMAGE DISPLAYS
    # ==========================================
    
    def profile_image_small(self, obj):
        """Jadvalda kichik profil rasm"""
        if obj.profile_image:
            return format_html(
                '<img src="{url}" width="40" height="40" '
                'style="border-radius: 50%; object-fit: cover; '
                'border: 2px solid #ddd;" />',
                url=obj.profile_image.url
            )
        initial = obj.first_name[0].upper() if obj.first_name else '?'
        return format_html(
            '<div style="width: 40px; height: 40px; '
            'background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
            'border-radius: 50%; display: flex; align-items: center; '
            'justify-content: center; color: white; font-weight: bold; '
            'font-size: 14px;">{initial}</div>',
            initial=initial
        )
    profile_image_small.short_description = '📷'
    
    def profile_image_preview(self, obj):
        """Tahrirlash sahifasida katta rasm"""
        if obj.profile_image:
            return format_html(
                '<img src="{url}" width="150" height="150" '
                'style="border-radius: 10px; object-fit: cover; '
                'box-shadow: 0 4px 12px rgba(0,0,0,0.15);" />',
                url=obj.profile_image.url
            )
        initial = obj.first_name[0].upper() if obj.first_name else '?'
        return format_html(
            '<div style="width: 150px; height: 150px; '
            'background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
            'border-radius: 10px; display: flex; align-items: center; '
            'justify-content: center; color: white; font-size: 48px; '
            'font-weight: bold;">{initial}</div>',
            initial=initial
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
        return format_html('<span style="color: #999;">{text}</span>', text='—')
    full_name_display.short_description = '👤 Ism'
    full_name_display.admin_order_field = 'first_name'
    
    def date_joined_display(self, obj):
        """Sana (chiroyli)"""
        date_str = obj.date_joined.strftime('%d.%m.%Y')
        time_str = obj.date_joined.strftime('%H:%M')
        return format_html(
            '{date} <small style="color: #888;">{time}</small>',
            date=date_str,
            time=time_str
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
                '<span style="color: #28a745; font-weight: bold;">{text}</span>',
                text='✅ Faol'
            )
        return format_html(
            '<span style="color: #dc3545; font-weight: bold;">{text}</span>',
            text='🚫 Bloklangan'
        )
    active_status_display.short_description = '⚡ Holat'
    active_status_display.admin_order_field = 'is_active'
    
    def staff_status_display(self, obj):
        """Admin rol"""
        if obj.is_superuser:
            return format_html(
                '<span style="color: #6f42c1; font-weight: bold;">{text}</span>',
                text='👑 Super'
            )
        elif obj.is_staff:
            return format_html(
                '<span style="color: #007bff; font-weight: bold;">{text}</span>',
                text='🛡️ Staff'
            )
        return format_html(
            '<span style="color: #6c757d;">{text}</span>',
            text='👤 User'
        )
    staff_status_display.short_description = '🔑 Rol'
    staff_status_display.admin_order_field = 'is_staff'
    
    # ==========================================
    # SUBSCRIPTION DISPLAYS
    # ==========================================
    
    def subscription_status_display(self, obj):
        """Obuna holati (qisqa)"""
        try:
            subscription = ClientTariff.objects.filter(
                user=obj,
                status='active',
                expires_at__gt=timezone.now()
            ).select_related('tariff').first()
            
            if subscription:
                days = (subscription.expires_at - timezone.now()).days
                
                if days <= 0:
                    return format_html(
                        '<span style="color: #dc3545; font-weight: bold;">{text}</span>',
                        text='🔥 Bugun!'
                    )
                elif days <= 3:
                    return format_html(
                        '<span style="color: #fd7e14; font-weight: bold;">{text}</span>',
                        text=f'⚠️ {days} kun'
                    )
                elif days <= 7:
                    return format_html(
                        '<span style="color: #ffc107; font-weight: bold;">{text}</span>',
                        text=f'📅 {days} kun'
                    )
                else:
                    return format_html(
                        '<span style="color: #28a745; font-weight: bold;">{text}</span>',
                        text=f'✅ {days} kun'
                    )
        except Exception:
            pass
        
        return format_html(
            '<span style="color: #dc3545;">{text}</span>',
            text="❌ Yo'q"
        )
    subscription_status_display.short_description = '💳 Obuna'
    
    def subscription_detail_display(self, obj):
        """Obuna tafsilotlari"""
        try:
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
                    '<div style="background: #f8f9fa; padding: 15px; '
                    'border-radius: 8px; border-left: 4px solid {color}; '
                    'max-width: 350px;">'
                    '<div style="margin-bottom: 10px; font-weight: bold; color: {color};">'
                    '{status}'
                    '</div>'
                    '<table style="width: 100%;">'
                    '<tr><td style="padding: 4px 0; color: #666;">📦 Tarif:</td>'
                    '<td style="padding: 4px 0; font-weight: bold;">{tariff}</td></tr>'
                    '<tr><td style="padding: 4px 0; color: #666;">💰 Narx:</td>'
                    '<td style="padding: 4px 0;">{price} so\'m</td></tr>'
                    '<tr><td style="padding: 4px 0; color: #666;">⏰ Tugash:</td>'
                    '<td style="padding: 4px 0;">{expires}</td></tr>'
                    '<tr><td style="padding: 4px 0; color: #666;">⏳ Qoldi:</td>'
                    '<td style="padding: 4px 0; font-weight: bold; color: {color};">'
                    '{days} kun</td></tr>'
                    '</table></div>',
                    color=color,
                    status=status_text,
                    tariff=subscription.tariff.name,
                    price=f'{subscription.tariff.price:,.0f}',
                    expires=subscription.expires_at.strftime('%d.%m.%Y %H:%M'),
                    days=days
                )
        except Exception:
            pass
        
        return format_html(
            '<div style="background: #fff3cd; padding: 15px; '
            'border-radius: 8px; border-left: 4px solid #ffc107; '
            'max-width: 350px;">'
            '<span style="color: #856404;">{text}</span></div>',
            text="⚠️ Faol obuna yo'q"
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
    
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('groups')
    



# ============================================
# users/admin.py - KONTENT ADMIN (SINGLE FILE)
# ============================================

# ... (existing User admin)


# ============================================
# KONTENT ADMIN
# ============================================

from .models import Kontent


@admin.register(Kontent)
class KontentAdmin(admin.ModelAdmin):
    """
    Kontent Admin Panel
    
    Single FileField for both image and video
    Auto-detects type and shows appropriate preview
    """
    
    # ==========================================
    # LIST DISPLAY
    # ==========================================
    list_display = (
        'media_preview_small',
        'title_display',
        'description_preview',
        'media_type_badge',
        'social_links_badges',
        'created_display',
    )
    
    list_display_links = ('title_display',)
    
    search_fields = ('title', 'description')
    
    list_filter = (
        ('created_at', admin.DateFieldListFilter),
    )
    
    ordering = ('-created_at',)
    
    readonly_fields = (
        'created_at',
        'media_preview_large',
        'social_links_card',
    )
    
    # ==========================================
    # FIELDSETS
    # ==========================================
    fieldsets = (
        ('📝 Asosiy ma\'lumotlar', {
            'fields': (
                'title',
                'description',
            ),
        }),
        ('🎬 Media', {
            'fields': (
                'media',
                'media_preview_large',
            ),
            'description': '✅ Rasm (JPG, PNG, WEBP) yoki Video (MP4, MOV, AVI) yuklang'
        }),
        ('🌐 Ijtimoiy tarmoqlar', {
            'fields': (
                'telegram_link',
                'instagram_link',
                'youtube_link',
                'social_links_card',
            ),
        }),
        ('📅 Vaqt', {
            'fields': ('created_at',),
        }),
    )
    
    list_per_page = 20
    
    # ==========================================
    # MEDIA DISPLAYS
    # ==========================================
    
    def media_preview_small(self, obj):
        """Small media preview - auto-detect type"""
        
        if not obj.media:
            return format_html(
                '<div style="width: 80px; height: 80px; background: #e0e0e0; '
                'border-radius: 8px; display: flex; align-items: center; '
                'justify-content: center; color: #999; font-size: 24px;">📄</div>'
            )
        
        # Video
        if obj.is_video:
            return format_html(
                '<div style="width: 80px; height: 80px; '
                'background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%); '
                'border-radius: 8px; display: flex; align-items: center; '
                'justify-content: center; color: white; font-size: 32px; '
                'box-shadow: 0 2px 8px rgba(0,0,0,0.1);">🎥</div>'
            )
        
        # Image
        if obj.is_image:
            return format_html(
                '<img src="{url}" width="80" height="80" '
                'style="border-radius: 8px; object-fit: cover; '
                'box-shadow: 0 2px 8px rgba(0,0,0,0.1);" />',
                url=obj.media.url
            )
        
        # Unknown
        return format_html(
            '<div style="width: 80px; height: 80px; background: #ffc107; '
            'border-radius: 8px; display: flex; align-items: center; '
            'justify-content: center; color: white; font-size: 24px;">❓</div>'
        )
    media_preview_small.short_description = '🎬'
    
    def media_preview_large(self, obj):
        """Large media preview - auto-detect type"""
        
        if not obj.media:
            return format_html(
                '<div style="background: #fff3cd; padding: 15px; '
                'border-radius: 8px; border-left: 4px solid #ffc107;">'
                '<span style="color: #856404;">⚠️ Media fayl yuklanmagan</span>'
                '</div>'
            )
        
        # Video
        if obj.is_video:
            return format_html(
                '<div>'
                '<h3 style="color: #2c3e50; margin-bottom: 10px;">🎥 Video</h3>'
                '<video controls style="max-width: 600px; width: 100%; '
                'border-radius: 12px; box-shadow: 0 4px 16px rgba(0,0,0,0.15);">'
                '<source src="{url}" type="video/mp4">'
                'Brauzer video ko\'rsatishni qo\'llab-quvvatlamaydi.'
                '</video>'
                '</div>',
                url=obj.media.url
            )
        
        # Image
        if obj.is_image:
            return format_html(
                '<div>'
                '<h3 style="color: #2c3e50; margin-bottom: 10px;">🖼️ Rasm</h3>'
                '<img src="{url}" style="max-width: 600px; width: 100%; '
                'border-radius: 12px; box-shadow: 0 4px 16px rgba(0,0,0,0.15);" />'
                '</div>',
                url=obj.media.url
            )
        
        # Unknown
        return format_html(
            '<div style="background: #fff3cd; padding: 15px; '
            'border-radius: 8px; border-left: 4px solid #ffc107;">'
            '<span style="color: #856404;">⚠️ Noma\'lum fayl turi</span><br>'
            '<a href="{url}" target="_blank">Faylni ochish</a>'
            '</div>',
            url=obj.media.url
        )
    media_preview_large.short_description = 'Media ko\'rinishi'
    
    def media_type_badge(self, obj):
        """Media type badge"""
        if not obj.media:
            return format_html('<span style="color: #999;">—</span>')
        
        if obj.is_video:
            return format_html(
                '<span style="background: #ff6b6b; color: white; '
                'padding: 4px 10px; border-radius: 12px; font-size: 11px; '
                'font-weight: bold;">🎥 VIDEO</span>'
            )
        
        if obj.is_image:
            return format_html(
                '<span style="background: #4caf50; color: white; '
                'padding: 4px 10px; border-radius: 12px; font-size: 11px; '
                'font-weight: bold;">🖼️ IMAGE</span>'
            )
        
        return format_html(
            '<span style="background: #ffc107; color: white; '
            'padding: 4px 10px; border-radius: 12px; font-size: 11px;">❓</span>'
        )
    media_type_badge.short_description = 'Turi'
    
    # ==========================================
    # TEXT DISPLAYS
    # ==========================================
    
    def title_display(self, obj):
        """Title"""
        return format_html(
            '<strong style="font-size: 14px; color: #2c3e50;">{title}</strong>',
            title=obj.title
        )
    title_display.short_description = '📰 Sarlavha'
    
    def description_preview(self, obj):
        """Description preview"""
        desc = obj.description[:80]
        if len(obj.description) > 80:
            desc += '...'
        
        return format_html(
            '<span style="color: #7f8c8d; font-size: 12px;">{text}</span>',
            text=desc
        )
    description_preview.short_description = '📄 Tavsif'
    
    def created_display(self, obj):
        """Created date"""
        date_str = obj.created_at.strftime('%d.%m.%Y')
        time_str = obj.created_at.strftime('%H:%M')
        
        return format_html(
            '<div style="text-align: center;">'
            '<div style="font-weight: bold; color: #2c3e50;">{date}</div>'
            '<div style="font-size: 11px; color: #95a5a6;">{time}</div>'
            '</div>',
            date=date_str,
            time=time_str
        )
    created_display.short_description = '📅 Sana'
    
    # ==========================================
    # SOCIAL LINKS
    # ==========================================
    
    def social_links_badges(self, obj):
        """Social links badges"""
        badges = []
        
        if obj.telegram_link:
            badges.append(
                '<span style="background: #0088cc; color: white; '
                'padding: 3px 8px; border-radius: 12px; font-size: 11px; '
                'display: inline-block; margin: 2px;">📱</span>'
            )
        
        if obj.instagram_link:
            badges.append(
                '<span style="background: #e1306c; color: white; '
                'padding: 3px 8px; border-radius: 12px; font-size: 11px; '
                'display: inline-block; margin: 2px;">📷</span>'
            )
        
        if obj.youtube_link:
            badges.append(
                '<span style="background: #ff0000; color: white; '
                'padding: 3px 8px; border-radius: 12px; font-size: 11px; '
                'display: inline-block; margin: 2px;">📹</span>'
            )
        
        if not badges:
            return format_html('<span style="color: #999;">—</span>')
        
        return format_html(''.join(badges))
    social_links_badges.short_description = '🌐'
    
    def social_links_card(self, obj):
        """Social links card"""
        if not (obj.telegram_link or obj.instagram_link or obj.youtube_link):
            return format_html(
                '<div style="background: #f8f9fa; padding: 15px; '
                'border-radius: 8px; border-left: 4px solid #dee2e6;">'
                '<span style="color: #6c757d;">ℹ️ Ijtimoiy tarmoq havolalari yo\'q</span>'
                '</div>'
            )
        
        links = []
        
        if obj.telegram_link:
            links.append(
                f'<div style="margin-bottom: 8px;">'
                f'<strong style="color: #0088cc;">📱 Telegram:</strong> '
                f'<a href="{obj.telegram_link}" target="_blank" '
                f'style="color: #0088cc; word-break: break-all;">{obj.telegram_link}</a>'
                f'</div>'
            )
        
        if obj.instagram_link:
            links.append(
                f'<div style="margin-bottom: 8px;">'
                f'<strong style="color: #e1306c;">📷 Instagram:</strong> '
                f'<a href="{obj.instagram_link}" target="_blank" '
                f'style="color: #e1306c; word-break: break-all;">{obj.instagram_link}</a>'
                f'</div>'
            )
        
        if obj.youtube_link:
            links.append(
                f'<div style="margin-bottom: 8px;">'
                f'<strong style="color: #ff0000;">📹 YouTube:</strong> '
                f'<a href="{obj.youtube_link}" target="_blank" '
                f'style="color: #ff0000; word-break: break-all;">{obj.youtube_link}</a>'
                f'</div>'
            )
        
        return format_html(
            '<div style="background: #e8f5e9; padding: 15px; '
            'border-radius: 8px; border-left: 4px solid #28a745;">'
            '{links}'
            '</div>',
            links=''.join(links)
        )
    social_links_card.short_description = 'Havolalar'