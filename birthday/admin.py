from django.contrib import admin
from django.utils.html import format_html
from .models import BirthdayWish, FCMToken


@admin.register(BirthdayWish)
class BirthdayWishAdmin(admin.ModelAdmin):
    list_display  = ['user_info', 'message_preview', 'year', 'sent_at_fmt']
    list_filter   = ['year']
    search_fields = ['user__phone_number', 'user__first_name', 'user__last_name']
    readonly_fields = ['user', 'message', 'year', 'sent_at']
    ordering      = ['-sent_at']

    def user_info(self, obj):
        name  = obj.user.get_full_name() or '—'
        phone = obj.user.phone_number
        init  = name[0].upper() if name != '—' else '?'
        return format_html(
            '''<div style="display:flex;align-items:center;gap:10px">
              <div style="width:36px;height:36px;border-radius:50%;
                background:linear-gradient(135deg,#b5687a,#e8c4cd);
                display:flex;align-items:center;justify-content:center;
                color:white;font-weight:800;font-size:13px">{}</div>
              <div>
                <div style="font-weight:700;color:#111;font-size:13px">{}</div>
                <div style="color:#b5687a;font-size:12px;font-family:monospace">{}</div>
              </div>
            </div>''', init, name, phone
        )
    user_info.short_description = 'Foydalanuvchi'

    def message_preview(self, obj):
        preview = obj.message[:80] + '...' if len(obj.message) > 80 else obj.message
        return format_html(
            '<div style="color:#374151;font-size:13px;max-width:400px">{}</div>',
            preview
        )
    message_preview.short_description = 'Tabriklash matni'

    def sent_at_fmt(self, obj):
        return format_html(
            '<span style="font-family:monospace;font-size:12px;color:#6b7280">{}</span>',
            obj.sent_at.strftime('%d.%m.%Y %H:%M')
        )
    sent_at_fmt.short_description = 'Yuborilgan vaqt'

    def has_add_permission(self, request):    return False
    def has_change_permission(self, request, obj=None): return False


@admin.register(FCMToken)
class FCMTokenAdmin(admin.ModelAdmin):
    list_display  = ['user_phone', 'token_short', 'updated_at']
    search_fields = ['user__phone_number']
    readonly_fields = ['user', 'token', 'created_at', 'updated_at']

    def user_phone(self, obj):
        return format_html(
            '<span style="font-family:monospace;color:#b5687a">{}</span>',
            obj.user.phone_number
        )
    user_phone.short_description = 'Telefon'

    def token_short(self, obj):
        return format_html(
            '<span style="font-family:monospace;font-size:11px;color:#6b7280">{}</span>',
            obj.token[:40] + '...'
        )
    token_short.short_description = 'FCM Token'

    def has_add_permission(self, request):    return False
    def has_change_permission(self, request, obj=None): return False