# ============================================
# users/admin.py - PROFESSIONAL ADMIN PANEL
# WITH CHARTS, STATISTICS & PAGINATION
# ============================================
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Count, Q
from datetime import timedelta
import json
from .models import User
from tariffs.models import ClientTariff


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Professional User Admin Panel with Statistics & Charts
    """
    
    # Custom template
    change_list_template = 'admin/users/user/change_list.html'
    
    # ==========================================
    # LIST DISPLAY
    # ==========================================
    list_display = (
        'profile_image_small',
        'phone_number',
        'full_name_display',
        'email',
        'gender_display',
        'birth_date_display',
        'language_display',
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
        ('birth_date', admin.DateFieldListFilter),
    )
    
    search_fields = (
        'phone_number',
        'email',
        'first_name',
        'last_name',
    )
    
    ordering = ('-date_joined',)
    
    # ==========================================
    # PAGINATION - 15 ta
    # ==========================================
    list_per_page = 15
    list_max_show_all = 100
    
    readonly_fields = (
        'date_joined',
        'last_login',
        'profile_image_preview',
        'subscription_detail_display',
        'age_display',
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
                'age_display',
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
                'gender',
                'birth_date',
                'language',
                'password1',
                'password2',
            ),
        }),
    )
    
    # ==========================================
    # CHANGELIST VIEW WITH STATISTICS
    # ==========================================
    
    def changelist_view(self, request, extra_context=None):
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=now.weekday())
        month_start = today_start.replace(day=1)
        year_start = today_start.replace(month=1, day=1)
        
        # Asosiy statistika
        total_users = User.objects.count()
        active_users = User.objects.filter(is_active=True).count()
        inactive_users = User.objects.filter(is_active=False).count()
        staff_users = User.objects.filter(is_staff=True).count()
        superusers = User.objects.filter(is_superuser=True).count()
        
        # Vaqt bo'yicha
        today_users = User.objects.filter(date_joined__gte=today_start).count()
        week_users = User.objects.filter(date_joined__gte=week_start).count()
        month_users = User.objects.filter(date_joined__gte=month_start).count()
        year_users = User.objects.filter(date_joined__gte=year_start).count()
        
        # Jins bo'yicha
        male_users = User.objects.filter(gender='male').count()
        female_users = User.objects.filter(gender='female').count()
        unknown_gender = User.objects.filter(Q(gender__isnull=True) | Q(gender='')).count()
        
        # Til bo'yicha
        uz_users = User.objects.filter(language='uz').count()
        ru_users = User.objects.filter(language='ru').count()
        en_users = User.objects.filter(language='en').count()
        
        # Obuna statistikasi
        users_with_subscription = ClientTariff.objects.filter(
            status='active',
            expires_at__gt=now
        ).values('user').distinct().count()
        
        users_without_subscription = total_users - users_with_subscription
        
        # Obuna tugayotganlar (3 kun ichida)
        expiring_soon = ClientTariff.objects.filter(
            status='active',
            expires_at__gt=now,
            expires_at__lte=now + timedelta(days=3)
        ).count()
        
        # Oxirgi 7 kun uchun chart data
        chart_data = []
        chart_labels = []
        for i in range(6, -1, -1):
            day = today_start - timedelta(days=i)
            day_end = day + timedelta(days=1)
            day_count = User.objects.filter(
                date_joined__gte=day,
                date_joined__lt=day_end
            ).count()
            chart_data.append(day_count)
            chart_labels.append(day.strftime('%d.%m'))
        
        # Oxirgi 6 oy uchun chart data
        monthly_data = []
        monthly_labels = []
        for i in range(5, -1, -1):
            month = (now.replace(day=1) - timedelta(days=i*30)).replace(day=1)
            if i > 0:
                next_month = (month + timedelta(days=32)).replace(day=1)
            else:
                next_month = now + timedelta(days=1)
            
            month_count = User.objects.filter(
                date_joined__gte=month,
                date_joined__lt=next_month
            ).count()
            monthly_data.append(month_count)
            monthly_labels.append(month.strftime('%b'))
        
        # Oxirgi login bo'yicha
        active_today = User.objects.filter(last_login__gte=today_start).count()
        active_week = User.objects.filter(last_login__gte=week_start).count()
        never_logged = User.objects.filter(last_login__isnull=True).count()
        
        extra_context = extra_context or {}
        extra_context['user_stats'] = {
            # Asosiy
            'total': total_users,
            'active': active_users,
            'inactive': inactive_users,
            'staff': staff_users,
            'superusers': superusers,
            
            # Vaqt bo'yicha
            'today': today_users,
            'week': week_users,
            'month': month_users,
            'year': year_users,
            
            # Jins
            'male': male_users,
            'female': female_users,
            'unknown_gender': unknown_gender,
            
            # Til
            'uz_users': uz_users,
            'ru_users': ru_users,
            'en_users': en_users,
            
            # Obuna
            'with_subscription': users_with_subscription,
            'without_subscription': users_without_subscription,
            'expiring_soon': expiring_soon,
            
            # Faollik
            'active_today': active_today,
            'active_week': active_week,
            'never_logged': never_logged,
            
            # Foizlar
            'active_percent': round((active_users / total_users * 100) if total_users > 0 else 0, 1),
            'subscription_percent': round((users_with_subscription / total_users * 100) if total_users > 0 else 0, 1),
            'male_percent': round((male_users / total_users * 100) if total_users > 0 else 0, 1),
            'female_percent': round((female_users / total_users * 100) if total_users > 0 else 0, 1),
        }
        
        # Chart data
        extra_context['chart_data'] = json.dumps(chart_data)
        extra_context['chart_labels'] = json.dumps(chart_labels)
        extra_context['monthly_data'] = json.dumps(monthly_data)
        extra_context['monthly_labels'] = json.dumps(monthly_labels)
        
        # Status chart
        extra_context['status_data'] = json.dumps([active_users, inactive_users])
        
        # Subscription chart
        extra_context['subscription_data'] = json.dumps([
            users_with_subscription, 
            users_without_subscription
        ])
        
        # Gender chart
        extra_context['gender_data'] = json.dumps([male_users, female_users, unknown_gender])
        
        # Language chart
        extra_context['language_data'] = json.dumps([uz_users, ru_users, en_users])
        
        return super().changelist_view(request, extra_context)
    
    # ==========================================
    # PROFILE IMAGE DISPLAYS
    # ==========================================
    
    def profile_image_small(self, obj):
        """Jadvalda kichik profil rasm"""
        if obj.profile_image:
            return format_html(
                '<img src="{url}" width="45" height="45" '
                'style="border-radius: 50%; object-fit: cover; '
                'border: 3px solid #e0e0e0; box-shadow: 0 2px 8px rgba(0,0,0,0.1);" />',
                url=obj.profile_image.url
            )
        initial = obj.first_name[0].upper() if obj.first_name else '?'
        colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe', '#43e97b', '#38f9d7']
        color = colors[hash(obj.phone_number or '') % len(colors)]
        return format_html(
            '<div style="width: 45px; height: 45px; '
            'background: linear-gradient(135deg, {color} 0%, {color}dd 100%); '
            'border-radius: 50%; display: flex; align-items: center; '
            'justify-content: center; color: white; font-weight: bold; '
            'font-size: 16px; box-shadow: 0 2px 8px rgba(0,0,0,0.15);">{initial}</div>',
            color=color,
            initial=initial
        )
    profile_image_small.short_description = ''
    
    def profile_image_preview(self, obj):
        """Tahrirlash sahifasida katta rasm"""
        if obj.profile_image:
            return format_html(
                '<img src="{url}" width="150" height="150" '
                'style="border-radius: 12px; object-fit: cover; '
                'box-shadow: 0 4px 15px rgba(0,0,0,0.2);" />',
                url=obj.profile_image.url
            )
        initial = obj.first_name[0].upper() if obj.first_name else '?'
        return format_html(
            '<div style="width: 150px; height: 150px; '
            'background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
            'border-radius: 12px; display: flex; align-items: center; '
            'justify-content: center; color: white; font-size: 48px; '
            'font-weight: bold; box-shadow: 0 4px 15px rgba(0,0,0,0.2);">{initial}</div>',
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
            return format_html(
                '<strong style="color: #2d3748;">{name}</strong>',
                name=name
            )
        return format_html('<span style="color: #a0aec0;">—</span>')
    full_name_display.short_description = 'Ism'
    full_name_display.admin_order_field = 'first_name'
    
    def date_joined_display(self, obj):
        """Sana (chiroyli)"""
        date_str = obj.date_joined.strftime('%d.%m.%Y')
        time_str = obj.date_joined.strftime('%H:%M')
        return format_html(
            '<span style="color: #2d3748;">{date}</span><br>'
            '<small style="color: #a0aec0;">{time}</small>',
            date=date_str,
            time=time_str
        )
    date_joined_display.short_description = 'Ro\'yxatdan'
    date_joined_display.admin_order_field = 'date_joined'
    
    # ==========================================
    # GENDER, BIRTH DATE, LANGUAGE DISPLAYS
    # ==========================================
    
    def gender_display(self, obj):
        """Jins ko'rsatish"""
        gender = getattr(obj, 'gender', None)
        if gender == 'male':
            return format_html(
                '<span style="background: linear-gradient(135deg, #60a5fa, #3b82f6); '
                'color: white; padding: 4px 10px; border-radius: 20px; '
                'font-size: 11px; font-weight: 600;">👨 Erkak</span>'
            )
        elif gender == 'female':
            return format_html(
                '<span style="background: linear-gradient(135deg, #f472b6, #ec4899); '
                'color: white; padding: 4px 10px; border-radius: 20px; '
                'font-size: 11px; font-weight: 600;">👩 Ayol</span>'
            )
        return format_html(
            '<span style="color: #a0aec0; font-size: 12px;">—</span>'
        )
    gender_display.short_description = 'Jins'
    gender_display.admin_order_field = 'gender'
    
    def birth_date_display(self, obj):
        """Tug'ilgan sana va yosh"""
        birth_date = getattr(obj, 'birth_date', None)
        if birth_date:
            age = (timezone.now().date() - birth_date).days // 365
            return format_html(
                '<span style="color: #2d3748;">{date}</span><br>'
                '<small style="color: #a0aec0;">{age} yosh</small>',
                date=birth_date.strftime('%d.%m.%Y'),
                age=age
            )
        return format_html('<span style="color: #a0aec0;">—</span>')
    birth_date_display.short_description = 'Tug\'ilgan'
    birth_date_display.admin_order_field = 'birth_date'
    
    def age_display(self, obj):
        """Yosh (detail view)"""
        birth_date = getattr(obj, 'birth_date', None)
        if birth_date:
            age = (timezone.now().date() - birth_date).days // 365
            return format_html(
                '<span style="background: #f0f4f8; padding: 8px 16px; '
                'border-radius: 8px; font-weight: 600; color: #2d3748;">'
                '{age} yosh</span>',
                age=age
            )
        return format_html(
            '<span style="color: #a0aec0;">Tug\'ilgan sana kiritilmagan</span>'
        )
    age_display.short_description = 'Yoshi'
    
    def language_display(self, obj):
        """Til ko'rsatish"""
        language = getattr(obj, 'language', None)
        lang_config = {
            'uz': ('🇺🇿', 'O\'zbek', '#22c55e'),
            'ru': ('🇷🇺', 'Rus', '#3b82f6'),
            'en': ('🇬🇧', 'English', '#8b5cf6'),
        }
        
        if language and language in lang_config:
            flag, name, color = lang_config[language]
            return format_html(
                '<span style="background: {color}22; color: {color}; '
                'padding: 4px 10px; border-radius: 20px; '
                'font-size: 11px; font-weight: 600;">{flag} {name}</span>',
                color=color,
                flag=flag,
                name=name
            )
        return format_html('<span style="color: #a0aec0;">—</span>')
    language_display.short_description = 'Til'
    language_display.admin_order_field = 'language'
    
    # ==========================================
    # STATUS DISPLAYS
    # ==========================================
    
    def active_status_display(self, obj):
        """Faol/Nofaol"""
        if obj.is_active:
            return format_html(
                '<span style="background: linear-gradient(135deg, #48bb78, #38a169); '
                'color: white; padding: 4px 10px; border-radius: 20px; '
                'font-size: 11px; font-weight: 600;">✓ Faol</span>'
            )
        return format_html(
            '<span style="background: linear-gradient(135deg, #fc8181, #f56565); '
            'color: white; padding: 4px 10px; border-radius: 20px; '
            'font-size: 11px; font-weight: 600;">✗ Blok</span>'
        )
    active_status_display.short_description = 'Holat'
    active_status_display.admin_order_field = 'is_active'
    
    def staff_status_display(self, obj):
        """Admin rol"""
        if obj.is_superuser:
            return format_html(
                '<span style="background: linear-gradient(135deg, #9f7aea, #805ad5); '
                'color: white; padding: 4px 10px; border-radius: 20px; '
                'font-size: 11px; font-weight: 600;">👑 Super</span>'
            )
        elif obj.is_staff:
            return format_html(
                '<span style="background: linear-gradient(135deg, #4299e1, #3182ce); '
                'color: white; padding: 4px 10px; border-radius: 20px; '
                'font-size: 11px; font-weight: 600;">🛡 Staff</span>'
            )
        return format_html(
            '<span style="background: #e2e8f0; color: #718096; '
            'padding: 4px 10px; border-radius: 20px; '
            'font-size: 11px; font-weight: 500;">👤 User</span>'
        )
    staff_status_display.short_description = 'Rol'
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
                        '<span style="background: linear-gradient(135deg, #fc8181, #f56565); '
                        'color: white; padding: 4px 8px; border-radius: 20px; '
                        'font-size: 10px; font-weight: 600;">🔥 Bugun!</span>'
                    )
                elif days <= 3:
                    return format_html(
                        '<span style="background: linear-gradient(135deg, #f6ad55, #ed8936); '
                        'color: white; padding: 4px 8px; border-radius: 20px; '
                        'font-size: 10px; font-weight: 600;">⚠ {days}k</span>',
                        days=days
                    )
                elif days <= 7:
                    return format_html(
                        '<span style="background: linear-gradient(135deg, #faf089, #ecc94b); '
                        'color: #744210; padding: 4px 8px; border-radius: 20px; '
                        'font-size: 10px; font-weight: 600;">{days}k</span>',
                        days=days
                    )
                else:
                    return format_html(
                        '<span style="background: linear-gradient(135deg, #68d391, #48bb78); '
                        'color: white; padding: 4px 8px; border-radius: 20px; '
                        'font-size: 10px; font-weight: 600;">✓ {days}k</span>',
                        days=days
                    )
        except Exception:
            pass
        
        return format_html(
            '<span style="background: #fed7d7; color: #c53030; '
            'padding: 4px 8px; border-radius: 20px; '
            'font-size: 10px; font-weight: 500;">✗</span>'
        )
    subscription_status_display.short_description = 'Obuna'
    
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
                    color = '#f56565'
                    bg = '#fff5f5'
                    status_text = '⚠️ Tez orada tugaydi!'
                elif days <= 7:
                    color = '#ed8936'
                    bg = '#fffaf0'
                    status_text = '📅 1 hafta ichida tugaydi'
                else:
                    color = '#48bb78'
                    bg = '#f0fff4'
                    status_text = '✅ Faol'
                
                return format_html(
                    '<div style="background: {bg}; padding: 20px; '
                    'border-radius: 12px; border-left: 4px solid {color}; '
                    'max-width: 400px; box-shadow: 0 2px 10px rgba(0,0,0,0.05);">'
                    '<div style="margin-bottom: 15px; font-weight: 700; color: {color}; '
                    'font-size: 14px;">{status}</div>'
                    '<table style="width: 100%; border-collapse: collapse;">'
                    '<tr><td style="padding: 8px 0; color: #718096; font-size: 13px;">📦 Tarif:</td>'
                    '<td style="padding: 8px 0; font-weight: 600; color: #2d3748;">{tariff}</td></tr>'
                    '<tr><td style="padding: 8px 0; color: #718096; font-size: 13px;">💰 Narx:</td>'
                    '<td style="padding: 8px 0; color: #2d3748;">{price} so\'m</td></tr>'
                    '<tr><td style="padding: 8px 0; color: #718096; font-size: 13px;">⏰ Tugash:</td>'
                    '<td style="padding: 8px 0; color: #2d3748;">{expires}</td></tr>'
                    '<tr><td style="padding: 8px 0; color: #718096; font-size: 13px;">⏳ Qoldi:</td>'
                    '<td style="padding: 8px 0; font-weight: 700; color: {color}; font-size: 16px;">'
                    '{days} kun</td></tr>'
                    '</table></div>',
                    bg=bg,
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
            '<div style="background: #fffaf0; padding: 20px; '
            'border-radius: 12px; border-left: 4px solid #ed8936; '
            'max-width: 400px;">'
            '<span style="color: #c05621; font-weight: 500;">'
            '⚠️ Faol obuna yo\'q</span></div>'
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