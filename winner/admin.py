import random
from django.contrib import admin
from django.shortcuts import render
from django.urls import path
from django.http import JsonResponse
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from .models import Winner           # ← modelni shu yerdan import qilamiz
from tariffs.models import ClientTariff


class WinnerAdmin(admin.ModelAdmin):

    def has_module_permission(self, request):
        return request.user.is_staff

    def has_view_permission(self, request, obj=None):
        return request.user.is_staff

    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('spin/',  self.admin_site.admin_view(self.spin_winner),   name='winner_spin'),
            path('clear/', self.admin_site.admin_view(self.clear_winners), name='winner_clear'),
        ]
        return custom_urls + urls

    def changelist_view(self, request, extra_context=None):
        if not self.has_module_permission(request):
            raise PermissionDenied

        now = timezone.now()

        active_count = ClientTariff.objects.filter(
            status='active',
            expires_at__gt=now
        ).values('user').distinct().count()

        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        today_count = Winner.objects.filter(selected_at__gte=today_start).count()

        winners_data = [
            {
                'phone':  w.user.phone_number,
                'tariff': w.tariff_name,
                'time':   w.selected_at.strftime('%d.%m.%Y %H:%M'),
            }
            for w in Winner.objects.select_related('user').all()
        ]

        return render(request, 'admin/winner/random_winner.html', {
            'title':          "G'olib Tanlash",
            'active_count':   active_count,
            'today_count':    today_count,
            'winners':        winners_data,
            'has_permission': True,
        })

    def spin_winner(self, request):
        if not request.user.is_staff:
            raise PermissionDenied

        now = timezone.now()

        active_qs = ClientTariff.objects.filter(
            status='active',
            expires_at__gt=now
        ).select_related('user', 'tariff')

        if not active_qs.exists():
            return JsonResponse({'success': False, 'error': 'Aktiv obunachi topilmadi'})

        # Unique userlar pool
        seen = set()
        pool = []
        for ct in active_qs:
            if ct.user_id not in seen:
                seen.add(ct.user_id)
                pool.append(ct)

        chosen      = random.choice(pool)
        user        = chosen.user
        tariff_name = chosen.tariff.name if chosen.tariff else '—'

        w = Winner.objects.create(user=user, tariff_name=tariff_name)

        return JsonResponse({
            'success':      True,
            'phone':        user.phone_number,
            'tariff':       tariff_name,
            'time':         w.selected_at.strftime('%d.%m.%Y %H:%M'),
            'active_count': len(pool),
        })

    def clear_winners(self, request):
        if not request.user.is_staff:
            raise PermissionDenied
        Winner.objects.all().delete()
        return JsonResponse({'success': True})


admin.site.register(Winner, WinnerAdmin)