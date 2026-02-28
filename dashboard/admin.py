# ============================================
# dashboard/admin.py
# ============================================

from django.contrib import admin
from django.shortcuts import render
from django.utils import timezone
from datetime import timedelta
from .models import DashboardView


@admin.register(DashboardView)
class DashboardAdmin(admin.ModelAdmin):
    """Dashboard Admin"""
    
    def has_module_permission(self, request):
        return request.user.has_perm('dashboard.view_dashboard')
    
    def has_view_permission(self, request, obj=None):
        return request.user.has_perm('dashboard.view_dashboard')
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def changelist_view(self, request, extra_context=None):
        """Dashboard view"""
        
        if not self.has_module_permission(request):
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
        
        from users.models import User
        from tariffs.models import ClientTariff
        
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=now.weekday())
        month_start = today_start.replace(day=1)
        
        # Users
        total_users = User.objects.count()
        users_today = User.objects.filter(date_joined__gte=today_start).count()
        users_this_week = User.objects.filter(date_joined__gte=week_start).count()
        users_this_month = User.objects.filter(date_joined__gte=month_start).count()
        active_users = User.objects.filter(last_login__gte=now - timedelta(days=7)).count()
        
        # Subscriptions
        valid_subs = ClientTariff.objects.filter(expires_at__gt=now)
        active_subscriptions = sum(1 for sub in valid_subs if sub.is_active())
        
        expiring_subs = ClientTariff.objects.filter(
            expires_at__gt=now,
            expires_at__lte=now + timedelta(days=7)
        )
        expiring_soon = sum(1 for sub in expiring_subs if sub.is_active())
        
        subscriptions_today = ClientTariff.objects.filter(created_at__gte=today_start).count()
        subscriptions_this_week = ClientTariff.objects.filter(created_at__gte=week_start).count()
        subscriptions_this_month = ClientTariff.objects.filter(created_at__gte=month_start).count()
        
        context = {
            'title': 'Dashboard',
            'site_title': 'XANNA Dashboard',
            'site_header': 'XANNA Admin',
            'total_users': total_users,
            'users_today': users_today,
            'users_this_week': users_this_week,
            'users_this_month': users_this_month,
            'active_users': active_users,
            'active_subscriptions': active_subscriptions,
            'expiring_soon': expiring_soon,
            'subscriptions_today': subscriptions_today,
            'subscriptions_this_week': subscriptions_this_week,
            'subscriptions_this_month': subscriptions_this_month,
        }
        
        return render(request, 'admin/dashboard/view.html', context)