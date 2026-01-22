# ============================================
# ai/admin.py - PROFESSIONAL ADMIN PANEL
# ============================================
from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Conversation, Message, MessageImage


# ============================================
# CATEGORY ADMIN
# ============================================

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Kategoriya admin
    
    Bu yerda AI ga buyruq beriladi!
    system_prompt 1000% ishlaydi!
    """
    list_display = (
        'image_preview',
        'name_uz',
        'name',
        'is_active_display',
        'order',
        'conversation_count',
    )
    
    list_display_links = ('name_uz',)
    list_editable = ('order',)
    list_filter = ('is_active',)
    search_fields = ('name', 'name_uz')
    ordering = ('order', 'name_uz')
    
    readonly_fields = ('image_preview_large', 'created_at', 'updated_at')
    
    fieldsets = (
        ('📝 Asosiy ma\'lumotlar', {
            'fields': (
                'name',
                'name_uz',
                'description',
            ),
        }),
        ('🖼️ Rasm', {
            'fields': (
                'image',
                'image_preview_large',
            ),
        }),
        ('🤖 AI BUYRUG\'I', {
            'fields': (
                'system_prompt',
            ),
            'description': '''
                ⚠️ MUHIM: Bu buyruqqa AI 1000%% amal qiladi!
                
                Yaxshi buyruq yozish qoidalari:
                1. Aniq va batafsil yozing
                2. AI kim ekanini ayting (Masalan: "Siz professional psixologsiz")
                3. Qanday javob berishi kerakligini yozing
                4. Nimalar qilmasligi kerakligini yozing
                5. Til va uslubni belgilang
            ''',
        }),
        ('⚙️ Sozlamalar', {
            'fields': (
                'is_active',
                'order',
            ),
        }),
        ('📅 Vaqt', {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',),
        }),
    )
    
    def image_preview(self, obj):
        """Kichik rasm (jadvalda)"""
        if obj.image:
            return format_html(
                '<img src="{}" width="50" height="50" '
                'style="border-radius: 8px; object-fit: cover;" />',
                obj.image.url
            )
        return format_html(
            '<div style="width: 50px; height: 50px; '
            'background: #f0f0f0; border-radius: 8px; '
            'display: flex; align-items: center; justify-content: center; '
            'color: #999; font-size: 20px;">📁</div>'
        )
    image_preview.short_description = '📷'
    
    def image_preview_large(self, obj):
        """Katta rasm (tahrirlashda)"""
        if obj.image:
            return format_html(
                '<img src="{}" width="200" height="200" '
                'style="border-radius: 12px; object-fit: cover; '
                'box-shadow: 0 4px 12px rgba(0,0,0,0.1);" />',
                obj.image.url
            )
        return format_html(
            '<div style="width: 200px; height: 200px; '
            'background: #f0f0f0; border-radius: 12px; '
            'display: flex; align-items: center; justify-content: center; '
            'color: #999; font-size: 48px;">📁</div>'
        )
    image_preview_large.short_description = 'Rasm'
    
    def is_active_display(self, obj):
        """Faol status"""
        if obj.is_active:
            return format_html(
                '<span style="color: #28a745; font-weight: bold;">✅ Faol</span>'
            )
        return format_html(
            '<span style="color: #dc3545;">❌ Nofaol</span>'
        )
    is_active_display.short_description = 'Status'
    is_active_display.admin_order_field = 'is_active'
    
    def conversation_count(self, obj):
        """Suhbatlar soni"""
        count = obj.conversations.count()
        return format_html(
            '<span style="color: #007bff; font-weight: bold;">{}</span>',
            count
        )
    conversation_count.short_description = '💬 Suhbatlar'


# ============================================
# MESSAGE IMAGE INLINE
# ============================================

class MessageImageInline(admin.TabularInline):
    """Xabar rasmlari (inline)"""
    model = MessageImage
    extra = 0
    readonly_fields = ('image_preview', 'uploaded_at')
    fields = ('image_preview', 'image', 'uploaded_at')
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="100" height="100" '
                'style="border-radius: 8px; object-fit: cover;" />',
                obj.image.url
            )
        return "—"
    image_preview.short_description = 'Preview'


# ============================================
# MESSAGE INLINE
# ============================================

class MessageInline(admin.TabularInline):
    """Xabarlar (inline)"""
    model = Message
    extra = 0
    readonly_fields = ('role_display', 'content_short', 'created_at')
    fields = ('role_display', 'content_short', 'created_at')
    ordering = ('created_at',)
    max_num = 50
    
    def role_display(self, obj):
        if obj.role == 'user':
            return format_html(
                '<span style="color: #007bff; font-weight: bold;">👤 User</span>'
            )
        return format_html(
            '<span style="color: #28a745; font-weight: bold;">🤖 AI</span>'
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
    """Suhbatlar admin"""
    list_display = (
        'id',
        'user_display',
        'category_display',
        'title_short',
        'message_count_display',
        'is_active_display',
        'created_at_display',
    )
    
    list_filter = ('is_active', 'category', 'created_at')
    search_fields = ('user__phone_number', 'user__first_name', 'title')
    ordering = ('-updated_at',)
    
    readonly_fields = ('created_at', 'updated_at')
    inlines = [MessageInline]
    
    fieldsets = (
        ('📋 Ma\'lumotlar', {
            'fields': (
                'user',
                'category',
                'title',
                'is_active',
            ),
        }),
        ('📅 Vaqt', {
            'fields': (
                'created_at',
                'updated_at',
            ),
        }),
    )
    
    def user_display(self, obj):
        return format_html(
            '<strong>{}</strong><br><small style="color: #666;">{}</small>',
            obj.user.get_full_name(),
            obj.user.phone_number
        )
    user_display.short_description = '👤 User'
    
    def category_display(self, obj):
        if obj.category.image:
            return format_html(
                '<img src="{}" width="24" height="24" '
                'style="border-radius: 4px; vertical-align: middle; margin-right: 8px;" />'
                '{}',
                obj.category.image.url,
                obj.category.name_uz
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
            '<span style="color: #007bff; font-weight: bold;">{}</span>',
            count
        )
    message_count_display.short_description = '💬'
    
    def is_active_display(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="color: #28a745;">✅ Faol</span>'
            )
        return format_html(
            '<span style="color: #999;">📦 Arxiv</span>'
        )
    is_active_display.short_description = 'Status'
    
    def created_at_display(self, obj):
        return obj.created_at.strftime('%d.%m.%Y %H:%M')
    created_at_display.short_description = '📅 Sana'


# ============================================
# MESSAGE ADMIN
# ============================================

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """Xabarlar admin"""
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
            '#{} - {}',
            obj.conversation.id,
            obj.conversation.user.get_full_name()
        )
    conversation_info.short_description = 'Suhbat'
    
    def role_display(self, obj):
        if obj.role == 'user':
            return format_html(
                '<span style="color: #007bff; font-weight: bold;">👤 User</span>'
            )
        return format_html(
            '<span style="color: #28a745; font-weight: bold;">🤖 AI</span>'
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
                '<span style="color: #fd7e14; font-weight: bold;">🖼️ {}</span>',
                count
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
    """Rasmlar admin"""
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
                '<img src="{}" width="60" height="60" '
                'style="border-radius: 8px; object-fit: cover;" />',
                obj.image.url
            )
        return '—'
    image_preview.short_description = '📷'
    
    def image_preview_large(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="300" '
                'style="border-radius: 12px; max-height: 400px; object-fit: contain;" />',
                obj.image.url
            )
        return '—'
    image_preview_large.short_description = 'Rasm'
    
    def message_info(self, obj):
        return format_html(
            'Xabar #{} - {}',
            obj.message.id,
            obj.message.conversation.user.get_full_name()
        )
    message_info.short_description = 'Xabar'
    
    def uploaded_at_display(self, obj):
        return obj.uploaded_at.strftime('%d.%m.%Y %H:%M')
    uploaded_at_display.short_description = '📅'