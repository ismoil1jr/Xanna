from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import MyBusiness


@admin.register(MyBusiness)
class MyBusinessAdmin(admin.ModelAdmin):
    list_display       = ['num', 'user_card', 'text_preview', 'created_at_fmt', 'obuna_status']
    list_display_links = ['text_preview']
    search_fields      = ['user__phone_number', 'user__first_name', 'user__last_name', 'text']
    list_filter        = ['created_at']
    readonly_fields    = ['user', 'text', 'created_at', 'full_text_card']
    ordering           = ['-created_at']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')

    def has_add_permission(self, request):    return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return True

    # ── # raqami
    def num(self, obj):
        ids = list(MyBusiness.objects.order_by('-created_at').values_list('id', flat=True))
        try:
            n = ids.index(obj.id) + 1
        except ValueError:
            return '—'
        medals = {1: '🥇', 2: '🥈', 3: '🥉'}
        if n in medals:
            return format_html('<span style="font-size:20px">{}</span>', medals[n])
        return format_html('<span style="color:#9ca3af;font-weight:700">{}</span>', n)
    num.short_description = '#'

    # ── User kartasi
    def user_card(self, obj):
        name  = obj.user.get_full_name() or '—'
        phone = obj.user.phone_number
        init  = name[0].upper() if name != '—' else '?'
        return format_html(
            '''
            <div style="display:flex;align-items:center;gap:10px;min-width:200px">
              <div style="
                width:40px;height:40px;border-radius:50%;flex-shrink:0;
                background:linear-gradient(135deg,#b5687a,#e8c4cd);
                display:flex;align-items:center;justify-content:center;
                color:white;font-weight:800;font-size:15px;">
                {}
              </div>
              <div>
                <div style="font-weight:700;color:#111827;font-size:13px;line-height:1.3">{}</div>
                <div style="
                  color:#b5687a;font-size:12px;
                  font-family:'Courier New',monospace;font-weight:600">
                  {}
                </div>
              </div>
            </div>
            ''',
            init, name, phone
        )
    user_card.short_description = 'Foydalanuvchi'

    # ── Matn ko'rinishi (qisqa)
    def text_preview(self, obj):
        preview = obj.text[:100] + '...' if len(obj.text) > 100 else obj.text
        return format_html(
            '''
            <div style="
              max-width:340px;color:#374151;font-size:13px;
              line-height:1.5;padding:8px 12px;
              background:#fdf8f6;border-left:3px solid #e8c4cd;
              border-radius:0 8px 8px 0;">
              {}
            </div>
            ''',
            preview
        )
    text_preview.short_description = 'Biznes haqida'

    # ── Vaqt
    def created_at_fmt(self, obj):
        now   = timezone.now()
        delta = now - obj.created_at
        if delta.days == 0:
            if delta.seconds < 3600:
                mins = delta.seconds // 60
                ago  = f'{mins} daqiqa oldin' if mins else 'hozirgina'
            else:
                ago = f'{delta.seconds // 3600} soat oldin'
        elif delta.days == 1:
            ago = 'kecha'
        elif delta.days < 7:
            ago = f'{delta.days} kun oldin'
        else:
            ago = obj.created_at.strftime('%d.%m.%Y')

        return format_html(
            '''
            <div>
              <div style="font-weight:600;color:#1f2937;font-size:13px">{}</div>
              <div style="color:#9ca3af;font-size:11px;margin-top:2px">{}</div>
            </div>
            ''',
            obj.created_at.strftime('%d.%m.%Y %H:%M'),
            ago
        )
    created_at_fmt.short_description = 'Vaqt'

    # ── Obuna holati
    def obuna_status(self, obj):
        from tariffs.models import ClientTariff
        now    = timezone.now()
        active = ClientTariff.objects.filter(
            user=obj.user, status='active', expires_at__gt=now
        ).exists()
        if active:
            return format_html(
                '<span style="background:#ecfdf5;border:1px solid #6ee7b7;'
                'color:#059669;padding:4px 12px;border-radius:20px;'
                'font-size:11px;font-weight:700;white-space:nowrap">✓ Aktiv</span>'
            )
        return format_html(
            '<span style="background:#fef2f2;border:1px solid #fca5a5;'
            'color:#dc2626;padding:4px 12px;border-radius:20px;'
            'font-size:11px;font-weight:700;white-space:nowrap">✗ Tugagan</span>'
        )
    obuna_status.short_description = 'Obuna'

    # ── Detail sahifasida to'liq matn
    def full_text_card(self, obj):
        return format_html(
            '''
            <div style="
              background:#fdf8f6;border:1px solid #e8c4cd;
              border-radius:16px;padding:24px;max-width:700px;
              font-size:15px;color:#1f2937;line-height:1.8;
              white-space:pre-wrap;font-family:'Georgia',serif;">
              {}
            </div>
            ''',
            obj.text
        )
    full_text_card.short_description = 'To\'liq matn'

    def get_fieldsets(self, request, obj=None):
        return [
            ('👤 Foydalanuvchi', {
                'fields': ['user'],
            }),
            ('💼 Biznes Matni', {
                'fields': ['full_text_card'],
            }),
            ('🕒 Vaqt', {
                'fields': ['created_at'],
            }),
        ]