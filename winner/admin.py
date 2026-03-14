import random
from django.contrib import admin
from django.shortcuts import render
from django.urls import path
from django.http import JsonResponse
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from .models import Winner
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
            path('delete/<int:winner_id>/', self.admin_site.admin_view(self.delete_winner), name='winner_delete'),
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

        winner_user_ids = set(Winner.objects.values_list('user_id', flat=True))

        eligible_count = ClientTariff.objects.filter(
            status='active',
            expires_at__gt=now
        ).exclude(user_id__in=winner_user_ids).values('user').distinct().count()

        winners_data = [
            {
                'id':     w.id,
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
            'eligible_count': eligible_count,
            'winners':        winners_data,
            'has_permission': True,
        })

    def spin_winner(self, request):
        if not request.user.is_staff:
            raise PermissionDenied

        now = timezone.now()

        # ✅ G'olib bo'lgan userlarni chiqarib tashlaymiz
        winner_user_ids = set(Winner.objects.values_list('user_id', flat=True))

        active_qs = ClientTariff.objects.filter(
            status='active',
            expires_at__gt=now
        ).exclude(user_id__in=winner_user_ids).select_related('user', 'tariff')

        if not active_qs.exists():
            return JsonResponse({
                'success': False,
                'error': "Barcha aktiv obunachilar allaqachon g'olib bo'lgan!"
            })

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
            'winner_id':    w.id,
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

    def delete_winner(self, request, winner_id):
        """Bitta g'olibni o'chirish — u qayta ishtirok eta oladi"""
        if not request.user.is_staff:
            raise PermissionDenied
        try:
            winner = Winner.objects.get(id=winner_id)
            winner.delete()
            return JsonResponse({'success': True})
        except Winner.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Topilmadi'})


admin.site.register(Winner, WinnerAdmin)