# ============================================
# users/admin.py - ULTIMATE WITHOUT HTML
# ✅ NO SEPARATE HTML TEMPLATE
# ✅ ALL INSIDE ADMIN.PY
# ✅ ANALYTICS IN READONLY FIELD
# ============================================
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils import timezone
from django.db.models import Count
from datetime import timedelta
from .models import User, Kontent
from tariffs.models import ClientTariff


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """💎 ULTIMATE USER ADMIN - NO HTML TEMPLATE"""
    
    list_display = (
        'profile_image_small',
        'phone_number',
        'full_name_display',
        'email',
        'subscription_status_display',
        'last_active_display',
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
        ('last_login', admin.DateFieldListFilter),
    )
    
    search_fields = ('phone_number', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    
    readonly_fields = (
        'date_joined',
        'last_login',
        'profile_image_preview',
        'subscription_detail_display',
        'activity_stats_display',
        'platform_analytics',  # ✅ NEW: Platform-wide analytics
    )
    
    fieldsets = (
        ('📊 Platform Analytics', {
            'fields': ('platform_analytics',),
            'classes': ('wide',),
        }),
        ('👤 Asosiy ma\'lumotlar', {
            'fields': ('phone_number', 'email', 'password'),
        }),
        ('📝 Shaxsiy ma\'lumotlar', {
            'fields': ('first_name', 'last_name', 'gender', 'birth_date', 'language'),
        }),
        ('🖼️ Profil rasmi', {
            'fields': ('profile_image', 'profile_image_preview'),
        }),
        ('✅ Status va ruxsatlar', {
            'fields': ('is_active', 'is_staff', 'is_superuser'),
        }),
        ('📊 Faollik', {
            'fields': ('activity_stats_display',),
        }),
        ('💳 Obuna', {
            'fields': ('subscription_detail_display',),
        }),
        ('👥 Guruhlar', {
            'fields': ('groups', 'user_permissions'),
            'classes': ('collapse',),
        }),
        ('📅 Vaqt', {
            'fields': ('date_joined', 'last_login'),
        }),
    )
    
    add_fieldsets = (
        ('👤 Asosiy', {
            'classes': ('wide',),
            'fields': ('phone_number', 'first_name', 'last_name', 'password1', 'password2'),
        }),
    )
    
    list_per_page = 50
    
    # ==========================================
    # ✅ PLATFORM ANALYTICS (shown in each user)
    # ==========================================
    def platform_analytics(self, obj=None):
        """✅ Beautiful analytics dashboard"""
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=now.weekday())
        month_start = today_start.replace(day=1)
        
        # Global stats
        total = User.objects.count()
        active = User.objects.filter(is_active=True).count()
        staff = User.objects.filter(is_staff=True).count()
        today_new = User.objects.filter(date_joined__gte=today_start).count()
        week_new = User.objects.filter(date_joined__gte=week_start).count()
        month_new = User.objects.filter(date_joined__gte=month_start).count()
        active_today = User.objects.filter(last_login__gte=today_start).count()
        
        # Subscriptions
        try:
            with_sub = ClientTariff.objects.filter(
                status='active',
                expires_at__gt=now
            ).values('user').distinct().count()
        except:
            with_sub = 0
        
        # Gender stats
        male = User.objects.filter(gender='male').count()
        female = User.objects.filter(gender='female').count()
        
        # Language stats
        uz = User.objects.filter(language='uz').count()
        ru = User.objects.filter(language='ru').count()
        en = User.objects.filter(language='en').count()
        
        html = f'''
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
            padding: 30px; border-radius: 16px; color: white; margin: 20px 0;">
            <h2 style="margin: 0 0 20px 0; font-size: 24px; font-weight: 700;">
                👥 Platforma Statistikasi
            </h2>
            
            <!-- Main Stats -->
            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-bottom: 20px;">
                <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 12px; text-align: center;">
                    <div style="font-size: 36px; font-weight: bold; margin-bottom: 8px;">{total}</div>
                    <div style="font-size: 13px; opacity: 0.9;">Jami userlar</div>
                </div>
                <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 12px; text-align: center;">
                    <div style="font-size: 36px; font-weight: bold; margin-bottom: 8px;">{active}</div>
                    <div style="font-size: 13px; opacity: 0.9;">✅ Faol</div>
                </div>
                <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 12px; text-align: center;">
                    <div style="font-size: 36px; font-weight: bold; margin-bottom: 8px;">{with_sub}</div>
                    <div style="font-size: 13px; opacity: 0.9;">💳 Obuna bilan</div>
                </div>
                <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 12px; text-align: center;">
                    <div style="font-size: 36px; font-weight: bold; margin-bottom: 8px;">{active_today}</div>
                    <div style="font-size: 13px; opacity: 0.9;">📅 Bugun faol</div>
                </div>
            </div>
            
            <!-- New Users -->
            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin-bottom: 20px;">
                <div style="background: rgba(255,255,255,0.15); padding: 16px; border-radius: 10px; text-align: center;">
                    <div style="font-size: 28px; font-weight: bold; margin-bottom: 6px;">{today_new}</div>
                    <div style="font-size: 12px; opacity: 0.85;">🆕 Bugun</div>
                </div>
                <div style="background: rgba(255,255,255,0.15); padding: 16px; border-radius: 10px; text-align: center;">
                    <div style="font-size: 28px; font-weight: bold; margin-bottom: 6px;">{week_new}</div>
                    <div style="font-size: 12px; opacity: 0.85;">📆 Shu hafta</div>
                </div>
                <div style="background: rgba(255,255,255,0.15); padding: 16px; border-radius: 10px; text-align: center;">
                    <div style="font-size: 28px; font-weight: bold; margin-bottom: 6px;">{month_new}</div>
                    <div style="font-size: 12px; opacity: 0.85;">🗓️ Shu oy</div>
                </div>
            </div>
            
            <!-- Demographics -->
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
                <div style="background: rgba(255,255,255,0.15); padding: 16px; border-radius: 10px;">
                    <div style="font-weight: 600; margin-bottom: 10px; font-size: 13px;">👫 Jins</div>
                    <div style="display: flex; justify-content: space-between;">
                        <div>Erkak: <strong>{male}</strong></div>
                        <div>Ayol: <strong>{female}</strong></div>
                    </div>
                </div>
                <div style="background: rgba(255,255,255,0.15); padding: 16px; border-radius: 10px;">
                    <div style="font-weight: 600; margin-bottom: 10px; font-size: 13px;">🌍 Til</div>
                    <div style="display: flex; justify-content: space-between;">
                        <div>UZ: <strong>{uz}</strong></div>
                        <div>RU: <strong>{ru}</strong></div>
                        <div>EN: <strong>{en}</strong></div>
                    </div>
                </div>
            </div>
        </div>
        '''
        
        return mark_safe(html)
    platform_analytics.short_description = '📊 Platform Analytics'
    
    # ==========================================
    # PROFILE IMAGES
    # ==========================================
    def profile_image_small(self, obj):
        if obj.profile_image:
            return format_html(
                '<img src="{url}" width="40" height="40" '
                'style="border-radius: 50%; object-fit: cover; border: 2px solid #ddd;" />',
                url=obj.profile_image.url
            )
        initial = obj.first_name[0].upper() if obj.first_name else '?'
        return format_html(
            '<div style="width: 40px; height: 40px; background: linear-gradient(135deg, #667eea, #764ba2); '
            'border-radius: 50%; display: flex; align-items: center; justify-content: center; '
            'color: white; font-weight: bold; font-size: 14px;">{initial}</div>',
            initial=initial
        )
    profile_image_small.short_description = '📷'
    
    def profile_image_preview(self, obj):
        if obj.profile_image:
            return format_html(
                '<img src="{url}" width="150" height="150" '
                'style="border-radius: 10px; object-fit: cover; box-shadow: 0 4px 12px rgba(0,0,0,0.15);" />',
                url=obj.profile_image.url
            )
        initial = obj.first_name[0].upper() if obj.first_name else '?'
        return format_html(
            '<div style="width: 150px; height: 150px; background: linear-gradient(135deg, #667eea, #764ba2); '
            'border-radius: 10px; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 48px; font-weight: bold;">{initial}</div>',
            initial=initial
        )
    profile_image_preview.short_description = 'Rasm'
    
    # ==========================================
    # TEXT DISPLAYS
    # ==========================================
    def full_name_display(self, obj):
        name = obj.get_full_name()
        return format_html('<strong>{name}</strong>', name=name) if name else format_html('<span style="color: #999;">—</span>')
    full_name_display.short_description = '👤 Ism'
    full_name_display.admin_order_field = 'first_name'
    
    def date_joined_display(self, obj):
        return format_html('{date} <small style="color: #888;">{time}</small>',
            date=obj.date_joined.strftime('%d.%m.%Y'),
            time=obj.date_joined.strftime('%H:%M'))
    date_joined_display.short_description = '📅 Ro\'yxat'
    date_joined_display.admin_order_field = 'date_joined'
    
    def last_active_display(self, obj):
        if not obj.last_login:
            return format_html('<span style="color: #999;">Hech qachon</span>')
        
        diff = timezone.now() - obj.last_login
        if diff.days == 0:
            text = f'{diff.seconds // 60} daqiqa oldin' if diff.seconds < 3600 else f'{diff.seconds // 3600} soat oldin'
            color = '#28a745'
        elif diff.days == 1:
            text, color = 'Kecha', '#ffc107'
        elif diff.days < 7:
            text, color = f'{diff.days} kun oldin', '#ffc107'
        else:
            text, color = f'{diff.days // 7} hafta oldin', '#dc3545'
        
        return format_html('<span style="color: {color}; font-weight: 500;">{text}</span>', color=color, text=text)
    last_active_display.short_description = '⏰ Oxirgi faollik'
    last_active_display.admin_order_field = 'last_login'
    
    # ==========================================
    # STATUS DISPLAYS
    # ==========================================
    def active_status_display(self, obj):
        if obj.is_active:
            return format_html('<span style="color: #28a745; font-weight: bold;">✅ Faol</span>')
        return format_html('<span style="color: #dc3545; font-weight: bold;">🚫 Bloklangan</span>')
    active_status_display.short_description = '⚡ Holat'
    active_status_display.admin_order_field = 'is_active'
    
    def staff_status_display(self, obj):
        if obj.is_superuser:
            return format_html('<span style="color: #6f42c1; font-weight: bold;">👑 Super</span>')
        elif obj.is_staff:
            return format_html('<span style="color: #007bff; font-weight: bold;">🛡️ Staff</span>')
        return format_html('<span style="color: #6c757d;">👤 User</span>')
    staff_status_display.short_description = '🔑 Rol'
    staff_status_display.admin_order_field = 'is_staff'
    
    # ==========================================
    # SUBSCRIPTION DISPLAYS
    # ==========================================
    def subscription_status_display(self, obj):
        try:
            subscription = ClientTariff.objects.filter(
                user=obj, status='active', expires_at__gt=timezone.now()
            ).select_related('tariff').first()
            
            if subscription:
                days = (subscription.expires_at - timezone.now()).days
                if days <= 0:
                    return format_html('<span style="color: #dc3545; font-weight: bold;">🔥 Bugun!</span>')
                elif days <= 3:
                    return format_html('<span style="color: #fd7e14; font-weight: bold;">⚠️ {days} kun</span>', days=days)
                elif days <= 7:
                    return format_html('<span style="color: #ffc107; font-weight: bold;">📅 {days} kun</span>', days=days)
                else:
                    return format_html('<span style="color: #28a745; font-weight: bold;">✅ {days} kun</span>', days=days)
        except:
            pass
        return format_html('<span style="color: #dc3545;">❌ Yo\'q</span>')
    subscription_status_display.short_description = '💳 Obuna'
    
    def subscription_detail_display(self, obj):
        try:
            subscription = ClientTariff.objects.filter(
                user=obj, status='active', expires_at__gt=timezone.now()
            ).select_related('tariff').first()
            
            if subscription:
                days = (subscription.expires_at - timezone.now()).days
                color = '#dc3545' if days <= 3 else ('#fd7e14' if days <= 7 else '#28a745')
                status = '⚠️ Tez orada!' if days <= 3 else ('📅 1 hafta' if days <= 7 else '✅ Faol')
                
                # ✅ FIXED: Price in SOM (/100)
                price_som = int(subscription.tariff.price / 100)
                formatted_price = f'{price_som:,}'.replace(',', ' ')
                
                return format_html(
                    '<div style="background: #f8f9fa; padding: 15px; border-radius: 8px; border-left: 4px solid {color}; max-width: 350px;">'
                    '<div style="margin-bottom: 10px; font-weight: bold; color: {color};">{status}</div>'
                    '<table style="width: 100%;">'
                    '<tr><td style="padding: 4px 0; color: #666;">📦 Tarif:</td><td style="padding: 4px 0; font-weight: bold;">{tariff}</td></tr>'
                    '<tr><td style="padding: 4px 0; color: #666;">💰 Narx:</td><td style="padding: 4px 0;">{price} so\'m</td></tr>'
                    '<tr><td style="padding: 4px 0; color: #666;">⏰ Tugash:</td><td style="padding: 4px 0;">{expires}</td></tr>'
                    '<tr><td style="padding: 4px 0; color: #666;">⏳ Qoldi:</td><td style="padding: 4px 0; font-weight: bold; color: {color};">{days} kun</td></tr>'
                    '</table></div>',
                    color=color, status=status, tariff=subscription.tariff.name,
                    price=formatted_price, expires=subscription.expires_at.strftime('%d.%m.%Y %H:%M'), days=days
                )
        except:
            pass
        return format_html('<div style="background: #fff3cd; padding: 15px; border-radius: 8px; border-left: 4px solid #ffc107; max-width: 350px;">'
            '<span style="color: #856404;">⚠️ Faol obuna yo\'q</span></div>')
    subscription_detail_display.short_description = 'Obuna tafsilotlari'
    
    def activity_stats_display(self, obj):
        try:
            from chat.models import Conversation
            chats = Conversation.objects.filter(user=obj).count()
        except:
            chats = 0
        
        try:
            from payment.models import PaymentTransaction
            payments = PaymentTransaction.objects.filter(user=obj, status='paid').count()
        except:
            payments = 0
        
        days = (timezone.now() - obj.date_joined).days
        
        return format_html(
            '<div style="background: #e8f5e9; padding: 15px; border-radius: 8px; border-left: 4px solid #28a745; max-width: 350px;">'
            '<table style="width: 100%;">'
            '<tr><td style="padding: 4px 0; color: #666;">💬 Suhbatlar:</td><td style="padding: 4px 0; font-weight: bold;">{chats}</td></tr>'
            '<tr><td style="padding: 4px 0; color: #666;">💰 To\'lovlar:</td><td style="padding: 4px 0; font-weight: bold;">{payments}</td></tr>'
            '<tr><td style="padding: 4px 0; color: #666;">📅 A\'zo:</td><td style="padding: 4px 0; font-weight: bold;">{days} kun</td></tr>'
            '</table></div>',
            chats=chats, payments=payments, days=days
        )
    activity_stats_display.short_description = 'Faollik'
    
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


# ==========================================
# KONTENT ADMIN (UNCHANGED)
# ==========================================
@admin.register(Kontent)
class KontentAdmin(admin.ModelAdmin):
    list_display = ('media_preview_small', 'title_display', 'description_preview', 'media_type_badge', 'social_links_badges', 'created_display')
    list_display_links = ('title_display',)
    search_fields = ('title', 'description')
    list_filter = (('created_at', admin.DateFieldListFilter),)
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'media_preview_large', 'social_links_card')
    fieldsets = (
        ('📝 Asosiy', {'fields': ('title', 'description')}),
        ('🎬 Media', {'fields': ('media', 'media_preview_large'), 'description': '✅ Rasm yoki Video'}),
        ('🌐 Ijtimoiy', {'fields': ('telegram_link', 'instagram_link', 'youtube_link', 'social_links_card')}),
        ('📅 Vaqt', {'fields': ('created_at',)}),
    )
    list_per_page = 20
    
    def media_preview_small(self, obj):
        if not obj.media:
            return format_html('<div style="width: 80px; height: 80px; background: #e0e0e0; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: #999; font-size: 24px;">📄</div>')
        if hasattr(obj, 'is_video') and obj.is_video:
            return format_html('<div style="width: 80px; height: 80px; background: linear-gradient(135deg, #ff6b6b, #ee5a6f); border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; font-size: 32px;">🎥</div>')
        if hasattr(obj, 'is_image') and obj.is_image:
            return format_html('<img src="{url}" width="80" height="80" style="border-radius: 8px; object-fit: cover;" />', url=obj.media.url)
        return format_html('<div style="width: 80px; height: 80px; background: #ffc107; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; font-size: 24px;">❓</div>')
    media_preview_small.short_description = '🎬'
    
    def media_preview_large(self, obj):
        if not obj.media:
            return format_html('<div style="background: #fff3cd; padding: 15px; border-radius: 8px;"><span style="color: #856404;">⚠️ Fayl yo\'q</span></div>')
        if hasattr(obj, 'is_video') and obj.is_video:
            return format_html('<div><h3 style="color: #2c3e50; margin-bottom: 10px;">🎥 Video</h3><video controls style="max-width: 600px; width: 100%; border-radius: 12px;"><source src="{url}" type="video/mp4"></video></div>', url=obj.media.url)
        if hasattr(obj, 'is_image') and obj.is_image:
            return format_html('<div><h3 style="color: #2c3e50; margin-bottom: 10px;">🖼️ Rasm</h3><img src="{url}" style="max-width: 600px; width: 100%; border-radius: 12px;" /></div>', url=obj.media.url)
        return format_html('<div style="background: #fff3cd; padding: 15px; border-radius: 8px;"><a href="{url}" target="_blank">Faylni ochish</a></div>', url=obj.media.url)
    media_preview_large.short_description = 'Media'
    
    def media_type_badge(self, obj):
        if not obj.media:
            return format_html('<span style="color: #999;">—</span>')
        if hasattr(obj, 'is_video') and obj.is_video:
            return format_html('<span style="background: #ff6b6b; color: white; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: bold;">🎥 VIDEO</span>')
        if hasattr(obj, 'is_image') and obj.is_image:
            return format_html('<span style="background: #4caf50; color: white; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: bold;">🖼️ IMAGE</span>')
        return format_html('<span style="background: #ffc107; color: white; padding: 4px 10px; border-radius: 12px; font-size: 11px;">❓</span>')
    media_type_badge.short_description = 'Turi'
    
    def title_display(self, obj):
        return format_html('<strong style="font-size: 14px; color: #2c3e50;">{title}</strong>', title=obj.title)
    title_display.short_description = '📰 Sarlavha'
    
    def description_preview(self, obj):
        desc = obj.description[:80] + '...' if len(obj.description) > 80 else obj.description
        return format_html('<span style="color: #7f8c8d; font-size: 12px;">{text}</span>', text=desc)
    description_preview.short_description = '📄 Tavsif'
    
    def created_display(self, obj):
        return format_html('<div style="text-align: center;"><div style="font-weight: bold; color: #2c3e50;">{date}</div><div style="font-size: 11px; color: #95a5a6;">{time}</div></div>',
            date=obj.created_at.strftime('%d.%m.%Y'), time=obj.created_at.strftime('%H:%M'))
    created_display.short_description = '📅 Sana'
    
    def social_links_badges(self, obj):
        badges = []
        if obj.telegram_link:
            badges.append('<span style="background: #0088cc; color: white; padding: 3px 8px; border-radius: 12px; font-size: 11px; margin: 2px;">📱</span>')
        if obj.instagram_link:
            badges.append('<span style="background: #e1306c; color: white; padding: 3px 8px; border-radius: 12px; font-size: 11px; margin: 2px;">📷</span>')
        if obj.youtube_link:
            badges.append('<span style="background: #ff0000; color: white; padding: 3px 8px; border-radius: 12px; font-size: 11px; margin: 2px;">📹</span>')
        return format_html(''.join(badges)) if badges else format_html('<span style="color: #999;">—</span>')
    social_links_badges.short_description = '🌐'
    
    def social_links_card(self, obj):
        if not (obj.telegram_link or obj.instagram_link or obj.youtube_link):
            return format_html('<div style="background: #f8f9fa; padding: 15px; border-radius: 8px;"><span style="color: #6c757d;">ℹ️ Havolalar yo\'q</span></div>')
        links = []
        if obj.telegram_link:
            links.append(f'<div style="margin-bottom: 8px;"><strong style="color: #0088cc;">📱 Telegram:</strong> <a href="{obj.telegram_link}" target="_blank" style="color: #0088cc;">{obj.telegram_link}</a></div>')
        if obj.instagram_link:
            links.append(f'<div style="margin-bottom: 8px;"><strong style="color: #e1306c;">📷 Instagram:</strong> <a href="{obj.instagram_link}" target="_blank" style="color: #e1306c;">{obj.instagram_link}</a></div>')
        if obj.youtube_link:
            links.append(f'<div style="margin-bottom: 8px;"><strong style="color: #ff0000;">📹 YouTube:</strong> <a href="{obj.youtube_link}" target="_blank" style="color: #ff0000;">{obj.youtube_link}</a></div>')
        return format_html('<div style="background: #e8f5e9; padding: 15px; border-radius: 8px;">{links}</div>', links=''.join(links))
    social_links_card.short_description = 'Havolalar'