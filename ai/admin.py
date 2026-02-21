# ============================================
# ai/admin.py - COMPLETE ADMIN (FIXED!)
# ============================================
from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Conversation, Message, MessageImage, DailyMotivation, UserStory
from django.utils import timezone
from datetime import timedelta



# ============================================
# CATEGORY ADMIN
# ============================================

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Category Admin - PROFESSIONAL VERSION"""
    
    list_display = (
        'image_preview',
        'title',          # ✅ Qisqa nom
        'name_short',     # ✅ To'liq nom (qisqacha)
        'is_active_display',
        'order',
        'conversation_count',
    )
    
    list_display_links = ('title',)
    list_editable = ('order',)
    list_filter = ('is_active',)
    search_fields = ('title', 'name')
    ordering = ('order', 'title')
    
    readonly_fields = ('image_preview_large', 'created_at', 'updated_at')
    
    fieldsets = (
        ('📝 Asosiy', {
            'fields': ('title', 'name', 'description'),
        }),
        ('🖼️ Rasm', {
            'fields': ('image', 'image_preview_large'),
        }),
        ('🤖 AI BUYRUG\'I', {
            'fields': ('system_prompt',),
        }),
        ('⚙️ Sozlamalar', {
            'fields': ('is_active', 'order'),
        }),
        ('📅 Vaqt', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
    
    def name_short(self, obj):
        """To'liq nom (qisqacha)"""
        if len(obj.name) > 60:
            return obj.name[:60] + '...'
        return obj.name
    name_short.short_description = 'To\'liq nom'
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{url}" width="50" height="50" '
                'style="border-radius: 8px; object-fit: cover;" />',
                url=obj.image.url
            )
        return format_html(
            '<div style="width: 50px; height: 50px; '
            'background: #f0f0f0; border-radius: 8px; '
            'display: flex; align-items: center; justify-content: center; '
            'color: #999; font-size: 20px;">{icon}</div>',
            icon='📁'
        )
    image_preview.short_description = '📷'
    
    def image_preview_large(self, obj):
        if obj.image:
            return format_html(
                '<img src="{url}" width="200" height="200" '
                'style="border-radius: 12px; object-fit: cover; '
                'box-shadow: 0 4px 12px rgba(0,0,0,0.1);" />',
                url=obj.image.url
            )
        return format_html(
            '<div style="width: 200px; height: 200px; '
            'background: #f0f0f0; border-radius: 12px; '
            'display: flex; align-items: center; justify-content: center; '
            'color: #999; font-size: 48px;">{icon}</div>',
            icon='📁'
        )
    image_preview_large.short_description = 'Rasm'
    
    def is_active_display(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="color: #28a745; font-weight: bold;">{text}</span>',
                text='✅ Faol'
            )
        return format_html(
            '<span style="color: #dc3545;">{text}</span>',
            text='❌ Nofaol'
        )
    is_active_display.short_description = 'Status'
    is_active_display.admin_order_field = 'is_active'
    
    def conversation_count(self, obj):
        count = obj.conversations.count()
        return format_html(
            '<span style="color: #007bff; font-weight: bold;">{count}</span>',
            count=count
        )
    conversation_count.short_description = '💬 Suhbatlar'



# ============================================
# MESSAGE IMAGE INLINE
# ============================================

class MessageImageInline(admin.TabularInline):
    model = MessageImage
    extra = 0
    readonly_fields = ('image_preview', 'uploaded_at')
    fields = ('image_preview', 'image', 'uploaded_at')
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{url}" width="100" height="100" '
                'style="border-radius: 8px; object-fit: cover;" />',
                url=obj.image.url
            )
        return "—"
    image_preview.short_description = 'Preview'


# ============================================
# MESSAGE INLINE
# ============================================

class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ('role_display', 'content_short', 'created_at')
    fields = ('role_display', 'content_short', 'created_at')
    ordering = ('created_at',)
    max_num = 50
    
    def role_display(self, obj):
        if obj.role == 'user':
            return format_html(
                '<span style="color: #007bff; font-weight: bold;">{text}</span>',
                text='👤 User'
            )
        return format_html(
            '<span style="color: #28a745; font-weight: bold;">{text}</span>',
            text='🤖 AI'
        )
    role_display.short_description = 'Kim'
    
    def content_short(self, obj):
        content = obj.content[:200]
        if len(obj.content) > 200:
            content += '...'
        return content
    content_short.short_description = 'Xabar'


# ============================================
# CONVERSATION ADMIN
# ============================================

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user_display',
        'category_display',
        'title_short',
        'message_count_display',
        'is_active_display',
        'time_remaining_display',
        'created_at_display',
    )
    
    list_filter = ('is_active', 'category', 'created_at')
    search_fields = ('user__phone_number', 'user__first_name', 'title')
    ordering = ('-updated_at',)
    
    readonly_fields = ('created_at', 'updated_at', 'expires_at', 'time_left')
    inlines = [MessageInline]
    
    fieldsets = (
        ('📋 Ma\'lumotlar', {
            'fields': ('user', 'category', 'title', 'is_active'),
        }),
        ('📅 Vaqt', {
            'fields': ('created_at', 'updated_at', 'expires_at', 'time_left'),
        }),
    )
    
    def user_display(self, obj):
        return format_html(
            '<strong>{name}</strong><br><small style="color: #666;">{phone}</small>',
            name=obj.user.get_full_name(),
            phone=obj.user.phone_number or ''
        )
    user_display.short_description = '👤 User'
    
    def category_display(self, obj):
        if obj.category.image:
            return format_html(
                '<img src="{url}" width="24" height="24" '
                'style="border-radius: 4px; vertical-align: middle; margin-right: 8px;" />'
                '{name}',
                url=obj.category.image.url,
                name=obj.category.name_uz
            )
        return obj.category.name_uz
    category_display.short_description = '📁 Kategoriya'
    
    def title_short(self, obj):
        if obj.title and len(obj.title) > 40:
            return obj.title[:40] + '...'
        return obj.title or '—'
    title_short.short_description = 'Sarlavha'
    
    def message_count_display(self, obj):
        count = obj.messages.count()
        return format_html(
            '<span style="color: #007bff; font-weight: bold;">{count}</span>',
            count=count
        )
    message_count_display.short_description = '💬'
    
    def is_active_display(self, obj):
        if obj.is_active and not obj.is_expired():
            return format_html(
                '<span style="color: #28a745;">{text}</span>',
                text='✅ Faol'
            )
        elif obj.is_expired():
            return format_html(
                '<span style="color: #fd7e14;">{text}</span>',
                text='⏰ Tugagan'
            )
        return format_html(
            '<span style="color: #999;">{text}</span>',
            text='📦 Arxiv'
        )
    is_active_display.short_description = 'Status'
    
    def time_remaining_display(self, obj):
        """Qolgan vaqt (list)"""
        if not obj.is_active:
            return '—'
        
        if obj.is_expired():
            return format_html('<span style="color: #dc3545;">❌</span>')
        
        minutes = obj.time_remaining_minutes
        if minutes > 60:
            hours = minutes / 60
            return format_html('<span style="color: #28a745;">%.1f h</span>' % hours)
        else:
            return format_html('<span style="color: #fd7e14;">%d m</span>' % minutes)
    time_remaining_display.short_description = '⏰'
    
    def time_left(self, obj):
        """Qolgan vaqt (detail)"""
        if not obj.is_active:
            return format_html('<span style="color: #999;">Deaktiv</span>')
        
        if obj.is_expired():
            return format_html(
                '<div style="padding: 12px; background: #ffebee; border-left: 4px solid #dc3545; border-radius: 6px;">'
                '<span style="color: #dc3545; font-weight: bold;">❌ Muddati o\'tgan</span>'
                '</div>'
            )
        
        minutes = obj.time_remaining_minutes
        hours = minutes / 60
        
        return format_html(
            '<div style="padding: 12px; background: #e8f5e9; border-left: 4px solid #28a745; border-radius: 6px;">'
            '<span style="color: #28a745; font-weight: bold;">🟢 %.1f soat qoldi</span>'
            '</div>' % hours
        )
    time_left.short_description = '⏰ Qolgan vaqt'
    
    def created_at_display(self, obj):
        return obj.created_at.strftime('%d.%m.%Y %H:%M')
    created_at_display.short_description = '📅 Sana'


# ============================================
# MESSAGE ADMIN
# ============================================

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'conversation_info',
        'role_display',
        'content_short',
        'image_count',
        'created_at_display',
    )
    
    list_filter = ('role', 'created_at')
    search_fields = ('content', 'conversation__user__phone_number')
    ordering = ('-created_at',)
    
    readonly_fields = ('created_at',)
    inlines = [MessageImageInline]
    
    def conversation_info(self, obj):
        return format_html(
            '#{conv_id} - {name}',
            conv_id=obj.conversation.id,
            name=obj.conversation.user.get_full_name()
        )
    conversation_info.short_description = 'Suhbat'
    
    def role_display(self, obj):
        if obj.role == 'user':
            return format_html(
                '<span style="color: #007bff; font-weight: bold;">{text}</span>',
                text='👤 User'
            )
        return format_html(
            '<span style="color: #28a745; font-weight: bold;">{text}</span>',
            text='🤖 AI'
        )
    role_display.short_description = 'Kim'
    
    def content_short(self, obj):
        content = obj.content[:100]
        if len(obj.content) > 100:
            content += '...'
        return content
    content_short.short_description = 'Xabar'
    
    def image_count(self, obj):
        count = obj.images.count()
        if count:
            return format_html(
                '<span style="color: #fd7e14; font-weight: bold;">{text}</span>',
                text='🖼️ %d' % count
            )
        return '—'
    image_count.short_description = '📷'
    
    def created_at_display(self, obj):
        return obj.created_at.strftime('%d.%m.%Y %H:%M')
    created_at_display.short_description = '📅'


# ============================================
# MESSAGE IMAGE ADMIN
# ============================================

@admin.register(MessageImage)
class MessageImageAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'image_preview',
        'message_info',
        'uploaded_at_display',
    )
    
    readonly_fields = ('image_preview_large', 'uploaded_at')
    ordering = ('-uploaded_at',)
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{url}" width="60" height="60" '
                'style="border-radius: 8px; object-fit: cover;" />',
                url=obj.image.url
            )
        return '—'
    image_preview.short_description = '📷'
    
    def image_preview_large(self, obj):
        if obj.image:
            return format_html(
                '<img src="{url}" width="300" '
                'style="border-radius: 12px; max-height: 400px; object-fit: contain;" />',
                url=obj.image.url
            )
        return '—'
    image_preview_large.short_description = 'Rasm'
    
    def message_info(self, obj):
        return format_html(
            'Xabar #{msg_id} - {name}',
            msg_id=obj.message.id,
            name=obj.message.conversation.user.get_full_name()
        )
    message_info.short_description = 'Xabar'
    
    def uploaded_at_display(self, obj):
        return obj.uploaded_at.strftime('%d.%m.%Y %H:%M')
    uploaded_at_display.short_description = '📅'


# ============================================
# DAILY MOTIVATION ADMIN
# ============================================

@admin.register(DailyMotivation)
class DailyMotivationAdmin(admin.ModelAdmin):
    list_display = (
        'user_display',
        'text_short',
        'created_at_display',
        'expires_at_display',
        'status_display',
    )
    
    list_filter = ('created_at',)
    search_fields = ('user__phone_number', 'user__first_name', 'text')
    readonly_fields = ('created_at', 'time_remaining_display')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('👤 Foydalanuvchi', {
            'fields': ('user',)
        }),
        ('💬 Motivatsiya', {
            'fields': ('text',)
        }),
        ('⏰ Vaqt', {
            'fields': ('created_at', 'expires_at', 'time_remaining_display')
        }),
    )
    
    def user_display(self, obj):
        return format_html(
            '<strong>{name}</strong><br><small style="color: #666;">{phone}</small>',
            name=obj.user.get_full_name(),
            phone=obj.user.phone_number or ''
        )
    user_display.short_description = '👤 User'
    
    def text_short(self, obj):
        if len(obj.text) > 100:
            return obj.text[:100] + '...'
        return obj.text
    text_short.short_description = '💬 Matn'
    
    def created_at_display(self, obj):
        return obj.created_at.strftime('%d.%m.%Y %H:%M')
    created_at_display.short_description = '📅 Yaratilgan'
    
    def expires_at_display(self, obj):
        if not obj.expires_at:
            return format_html('<span style="color: #999;">—</span>')
        return obj.expires_at.strftime('%d.%m.%Y %H:%M')
    expires_at_display.short_description = '⏰ Tugash'
    
    def status_display(self, obj):
        if obj.is_expired():
            return format_html(
                '<span style="color: #dc3545; font-weight: bold;">{text}</span>',
                text='❌ Eskirgan'
            )
        return format_html(
            '<span style="color: #28a745; font-weight: bold;">{text}</span>',
            text='✅ Faol'
        )
    status_display.short_description = 'Status'
    
    def time_remaining_display(self, obj):
        """Qolgan vaqt"""
        if not obj.expires_at:
            return format_html('<span style="color: #999;">Belgilanmagan</span>')
        
        if obj.is_expired():
            return format_html('<span style="color: #dc3545;">Tugagan</span>')
        
        remaining = obj.expires_at - timezone.now()
        hours = int(remaining.total_seconds() / 3600)
        minutes = int((remaining.total_seconds() % 3600) / 60)
        
        return format_html(
            '<span style="color: #28a745; font-weight: bold;">%d soat %d daqiqa</span>' % (hours, minutes)
        )
    time_remaining_display.short_description = '⏳ Qolgan vaqt'


# ============================================
# ai/admin.py - MOTIVATION ADMIN (SIMPLIFIED!)
# ============================================

from django.contrib import admin
from django.utils.html import format_html
from .models import Motivation


@admin.register(Motivation)
class MotivationAdmin(admin.ModelAdmin):
    """
    MOTIVATSIYA ADMIN
    
    ✅ SODDA VERSIYA:
    - Faqat text va is_active
    - {user_name} placeholder avtomatik replace bo'ladi
    """
    
    list_display = [
        'id',
        'text_preview',
        'placeholder_badge',
        'is_active_badge',
        'is_active',
    ]
    
    list_filter = ['is_active', 'created_at']
    search_fields = ['text']
    list_editable = ['is_active']
    ordering = ['id']
    
    fieldsets = (
        ('💬 Motivatsiya Matni', {
            'fields': ('text',),
            'description': '✅ {user_name} ishlatish mumkin - avtomatik user ismiga almashadi!<br>'
                          'Misol: "{user_name}, bugun D vitamini ichish vaqti!"'
        }),
        ('⚙️ Sozlamalar', {
            'fields': ('is_active',)
        }),
        ('📅 Vaqt', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at']
    
    # ========================================
    # DISPLAY METHODS
    # ========================================
    
    def text_preview(self, obj):
        """Matn preview"""
        text = obj.text[:100] if len(obj.text) > 100 else obj.text
        if len(obj.text) > 100:
            text += '...'
        
        # Highlight {user_name}
        text_html = text.replace('{user_name}', '<strong style="color: #007bff; background: #e7f3ff; padding: 2px 6px; border-radius: 3px;">{user_name}</strong>')
        
        return format_html(
            '<div style="max-width: 600px; line-height: 1.5;">{}</div>',
            text_html
        )
    text_preview.short_description = '💬 Matn'
    
    def placeholder_badge(self, obj):
        """Placeholder mavjudligi"""
        if '{user_name}' in obj.text:
            return format_html(
                '<span style="background: #28a745; color: white; padding: 4px 10px; '
                'border-radius: 4px; font-size: 11px; font-weight: bold;">✅ SHAXSIY</span>'
            )
        return format_html(
            '<span style="background: #6c757d; color: white; padding: 4px 10px; '
            'border-radius: 4px; font-size: 11px;">⚪ UMUMIY</span>'
        )
    placeholder_badge.short_description = '👤'
    
    def is_active_badge(self, obj):
        """Status badge"""
        if obj.is_active:
            return format_html(
                '<span style="color: #28a745; font-weight: bold; font-size: 16px;">✅</span>'
            )
        return format_html(
            '<span style="color: #6c757d; font-size: 16px;">❌</span>'
        )
    is_active_badge.short_description = 'Status'
    
    # ========================================
    # ACTIONS
    # ========================================
    
    actions = ['activate_selected', 'deactivate_selected', 'add_placeholder']
    
    def activate_selected(self, request, queryset):
        """Aktivlashtirish"""
        count = queryset.update(is_active=True)
        self.message_user(request, f'✅ {count} ta motivatsiya aktivlashtirildi.')
    activate_selected.short_description = "✅ Aktivlashtirish"
    
    def deactivate_selected(self, request, queryset):
        """Deaktivlashtirish"""
        count = queryset.update(is_active=False)
        self.message_user(request, f'❌ {count} ta motivatsiya deaktivatsiya qilindi.')
    deactivate_selected.short_description = "❌ Deaktivatsiya qilish"
    
    def add_placeholder(self, request, queryset):
        """
        {user_name} placeholder qo'shish
        Faqat placeholder bo'lmaganlarga
        """
        count = 0
        for obj in queryset:
            if '{user_name}' not in obj.text:
                # Birinchi so'zni {user_name} bilan almashtirish
                words = obj.text.split()
                if words:
                    words[0] = '{user_name},'
                    obj.text = ' '.join(words)
                    obj.save()
                    count += 1
        
        self.message_user(request, f'👤 {count} ta motivatsiyaga {{user_name}} qo\'shildi.')
    add_placeholder.short_description = "👤 {user_name} qo'shish"
    
    # ========================================
    # FORM HELP TEXT
    # ========================================
    
    def get_form(self, request, obj=None, **kwargs):
        """Form help text"""
        form = super().get_form(request, obj, **kwargs)
        
        form.base_fields['text'].help_text = (
            '<strong style="color: #28a745;">✅ {user_name} ishlatish mumkin!</strong><br><br>'
            '<strong>Misol:</strong><br>'
            '• {user_name}, bugun D vitamini ichish vaqti! 🌞<br>'
            '• {user_name}, ertalab 10 daqiqa cho\'zish ajoyib boshlanish 🧘<br>'
            '• {user_name}, bugun sen ajoyib narsalarga qodirsan! 🌟<br><br>'
            '<strong>Natija (Ismoil uchun):</strong><br>'
            '• Ismoil, bugun D vitamini ichish vaqti! 🌞'
        )
        
        return form
    

# ============================================
# USER STORY ADMIN (YANGI!)
# ============================================

@admin.register(UserStory)
class UserStoryAdmin(admin.ModelAdmin):
    """
    ✅ PROFESSIONAL USER STORY ADMIN
    """
    
    list_display = (
        'id',
        'status_icon',
        'user_display',
        'image_preview',
        'ai_response_preview',
        'time_remaining_display',
        'created_at_display',
    )
    
    list_filter = ('is_active', 'created_at')
    search_fields = ('user__phone_number', 'user__first_name', 'user__last_name', 'ai_response')
    ordering = ('-created_at',)
    
    readonly_fields = ('image_preview_large', 'ai_response_formatted', 'created_at', 'expires_at', 'time_left')
    
    fieldsets = (
        ('👤 Foydalanuvchi', {
            'fields': ('user', 'created_at')
        }),
        ('📸 Story Rasm', {
            'fields': ('image', 'image_preview_large', 'is_active')
        }),
        ('🤖 AI Tahlili', {
            'fields': ('ai_response_formatted',)
        }),
        ('⏰ Vaqt', {
            'fields': ('expires_at', 'time_left')
        }),
    )
    
    actions = ['deactivate_stories', 'activate_stories']
    
    # ========================================
    # LIST DISPLAY METHODS
    # ========================================
    
    def status_icon(self, obj):
        """Status belgisi"""
        if obj.is_active and not obj.is_expired():
            return format_html('<span style="font-size: 18px;">🟢</span>')
        return format_html('<span style="font-size: 18px;">⚪</span>')
    status_icon.short_description = '●'
    
    def user_display(self, obj):
        """User ma'lumoti"""
        return format_html(
            '<strong>{name}</strong><br><small style="color: #666;">{phone}</small>',
            name=obj.user.get_full_name(),
            phone=obj.user.phone_number or obj.user.email
        )
    user_display.short_description = '👤 User'
    
    def image_preview(self, obj):
        """Kichik rasm (list)"""
        if obj.image:
            return format_html(
                '<img src="{url}" width="60" height="60" '
                'style="border-radius: 8px; object-fit: cover; border: 2px solid #ddd;" />',
                url=obj.image.url
            )
        return '—'
    image_preview.short_description = '📸'
    
    def image_preview_large(self, obj):
        """Katta rasm (detail)"""
        if obj.image:
            return format_html(
                '<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">'
                '<img src="{url}" style="max-width: 500px; max-height: 500px; border-radius: 15px; '
                'box-shadow: 0 4px 12px rgba(0,0,0,0.15);" />'
                '</div>',
                url=obj.image.url
            )
        return '—'
    image_preview_large.short_description = '📸 Story Rasm'
    
    def ai_response_preview(self, obj):
        """AI javob qisqacha (list)"""
        if obj.ai_response:
            text = obj.ai_response[:80]
            if len(obj.ai_response) > 80:
                text += '...'
            return format_html(
                '<div style="max-width: 300px; font-size: 12px; line-height: 1.4; color: #555;">{text}</div>',
                text=text
            )
        return format_html('<span style="color: #999;">AI tahlil yo\'q</span>')
    ai_response_preview.short_description = '🤖 AI Tavsiya'
    
    def ai_response_formatted(self, obj):
        """AI javob to'liq (detail)"""
        if not obj.ai_response:
            return format_html('<p style="color: #999;">AI tavsiya yo\'q</p>')
        
        # Qatorlarni ajratish
        lines = obj.ai_response.split('\n')
        formatted = []
        
        for line in lines:
            if not line.strip():
                continue
            
            # Emoji bilan boshlanganlarni highlight qilish
            if any(emoji in line for emoji in ['💖', '🌿', '💊', '🚶', '🎯', '✨', '💪']):
                formatted.append(
                    '<div style="padding: 12px; margin: 8px 0; background: linear-gradient(to right, #f0f8ff, #e6f7ff); '
                    'border-left: 4px solid #4CAF50; border-radius: 6px;">'
                    '<strong style="font-size: 14px; color: #333;">' + line + '</strong>'
                    '</div>'
                )
            else:
                formatted.append(
                    '<p style="margin: 6px 0; padding-left: 16px; font-size: 13px; color: #555; line-height: 1.6;">' 
                    + line + 
                    '</p>'
                )
        
        return format_html(
            '<div style="background: white; padding: 24px; border-radius: 12px; border: 1px solid #e0e0e0; '
            'box-shadow: 0 2px 8px rgba(0,0,0,0.05);">'
            '<h3 style="color: #4CAF50; margin: 0 0 16px 0; font-size: 16px; font-weight: 600;">'
            '🤖 AI Tahlili va Tavsiyalar</h3>'
            '{content}'
            '</div>',
            content=''.join(formatted)
        )
    ai_response_formatted.short_description = '🤖 AI Tavsiyasi (To\'liq)'
    
    def time_remaining_display(self, obj):
        """Qolgan vaqt (list)"""
        if not obj.is_active:
            return format_html('<span style="color: #999;">⚪</span>')
        
        if obj.is_expired():
            return format_html('<span style="color: #dc3545;">❌</span>')
        
        hours = obj.time_remaining_hours
        
        if hours > 12:
            return format_html('<span style="color: #28a745;">🟢 %.1fh</span>' % hours)
        elif hours > 6:
            return format_html('<span style="color: #fd7e14;">🟡 %.1fh</span>' % hours)
        else:
            return format_html('<span style="color: #dc3545;">🔴 %.1fh</span>' % hours)
    time_remaining_display.short_description = '⏰'
    
    def time_left(self, obj):
        """Qolgan vaqt (detail)"""
        if not obj.is_active:
            return format_html('<span style="color: #999; font-size: 14px;">⚪ Deaktiv</span>')
        
        if obj.is_expired():
            return format_html(
                '<div style="padding: 12px; background: #ffebee; border-left: 4px solid #dc3545; border-radius: 6px;">'
                '<span style="color: #dc3545; font-weight: bold; font-size: 14px;">❌ Muddati o\'tgan</span>'
                '</div>'
            )
        
        hours = obj.time_remaining_hours
        
        if hours > 12:
            bg = '#e8f5e9'
            border = '#28a745'
            color = '#28a745'
            icon = '🟢'
            status = 'Faol'
        elif hours > 6:
            bg = '#fff3e0'
            border = '#fd7e14'
            color = '#fd7e14'
            icon = '🟡'
            status = 'Tez tugaydi'
        else:
            bg = '#ffebee'
            border = '#dc3545'
            color = '#dc3545'
            icon = '🔴'
            status = 'Oz qoldi'
        
        return format_html(
            '<div style="padding: 12px; background: %s; border-left: 4px solid %s; border-radius: 6px;">'
            '<span style="color: %s; font-weight: bold; font-size: 14px;">%s %s - %.1f soat</span>'
            '</div>' % (bg, border, color, icon, status, hours)
        )
    time_left.short_description = '⏰ Qolgan vaqt'
    
    def created_at_display(self, obj):
        """Yaratilgan vaqt"""
        return obj.created_at.strftime('%d.%m.%Y %H:%M')
    created_at_display.short_description = '📅'
    
    # ========================================
    # ACTIONS
    # ========================================
    
    def deactivate_stories(self, request, queryset):
        """Storylarni deaktivatsiya qilish"""
        count = queryset.update(is_active=False)
        self.message_user(request, '%d ta story deaktivatsiya qilindi.' % count)
    deactivate_stories.short_description = "Tanlangan storylarni deaktivatsiya qilish"
    
    def activate_stories(self, request, queryset):
        """Storylarni aktivatsiya qilish"""
        count = queryset.update(is_active=True)
        self.message_user(request, '%d ta story aktivatsiya qilindi.' % count)
    activate_stories.short_description = "Tanlangan storylarni aktivatsiya qilish"