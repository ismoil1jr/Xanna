from django.contrib import admin
from django.shortcuts import render
from django.utils import timezone
from django.urls import path
from django.http import HttpResponseRedirect, JsonResponse
from django.urls import reverse
from django.core.exceptions import PermissionDenied
from datetime import timedelta
from .models import CallLog, CallCenterPermissions
from payment.models import PaymentTransaction


@admin.register(CallCenterPermissions)
class CallCenterAdmin(admin.ModelAdmin):

    def has_module_permission(self, request):
        return request.user.has_perm('callcenter.view_call_center')

    def has_view_permission(self, request, obj=None):
        return request.user.has_perm('callcenter.view_call_center')

    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('mark-called/<int:payment_id>/',
                 self.admin_site.admin_view(self.mark_called),
                 name='callcenter_mark_called'),
            path('unmark/<int:payment_id>/',
                 self.admin_site.admin_view(self.unmark_called),
                 name='callcenter_unmark'),
        ]
        return custom_urls + urls

    def changelist_view(self, request, extra_context=None):
        if not self.has_module_permission(request):
            raise PermissionDenied

        all_pending = PaymentTransaction.objects.filter(
            status='pending'
        ).select_related('user', 'tariff').order_by('-created_at')

        called_payment_ids = set(
            CallLog.objects.values_list('payment_id', flat=True).distinct()
        )

        pending_list = []
        marked_list = []
        seen_phones = set()

        for payment in all_pending:
            if not payment.pk:
                continue
            phone = payment.user.phone_number if payment.user else None
            if phone and phone in seen_phones:
                continue
            if phone:
                seen_phones.add(phone)

            is_called = payment.pk in called_payment_ids
            entry = {'payment': payment, 'pid': payment.pk}

            if is_called:
                call_log = CallLog.objects.filter(
                    payment=payment
                ).select_related('agent').first()
                entry['call_log'] = call_log
                marked_list.append(entry)
            else:
                pending_list.append(entry)

        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=now.weekday())
        month_start = today_start.replace(day=1)
        agent_calls = CallLog.objects.filter(agent=request.user)

        stats = {
            'total_pending': len(pending_list),
            'total_marked': len(marked_list),
            'calls_today': agent_calls.filter(called_at__gte=today_start).count(),
            'calls_week': agent_calls.filter(called_at__gte=week_start).count(),
            'calls_month': agent_calls.filter(called_at__gte=month_start).count(),
            'calls_total': agent_calls.count(),
        }

        return render(request, 'admin/callcenter/dashboard.html', {
            'title': 'Call Center',
            'pending_list': pending_list,
            'marked_list': marked_list,
            'stats': stats,
            'has_permission': True,
        })

    def mark_called(self, request, payment_id):
        if not request.user.has_perm('callcenter.mark_as_called'):
            raise PermissionDenied

        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

        try:
            payment = PaymentTransaction.objects.get(pk=payment_id)
            if not CallLog.objects.filter(payment=payment).exists():
                CallLog.objects.create(
                    payment=payment, agent=request.user, notes='Qongiroq qilindi'
                )
            if is_ajax:
                return JsonResponse({'success': True})
            self.message_user(request, f'✅ {payment.user.get_full_name()} belgilandi.')
        except PaymentTransaction.DoesNotExist:
            if is_ajax:
                return JsonResponse({'success': False})
            self.message_user(request, '❌ Topilmadi.', level='error')

        return HttpResponseRedirect(
            reverse('admin:callcenter_callcenterpermissions_changelist')
        )

    def unmark_called(self, request, payment_id):
        if not request.user.has_perm('callcenter.mark_as_called'):
            raise PermissionDenied
        try:
            payment = PaymentTransaction.objects.get(pk=payment_id)
            CallLog.objects.filter(payment=payment).delete()
            self.message_user(request, f'↩️ {payment.user.get_full_name()} qaytarildi.')
        except PaymentTransaction.DoesNotExist:
            self.message_user(request, '❌ Topilmadi.', level='error')
        return HttpResponseRedirect(
            reverse('admin:callcenter_callcenterpermissions_changelist')
        )