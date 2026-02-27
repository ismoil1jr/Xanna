# ============================================
# dashboard/admin.py - FINAL FIX!
# Uses: expires_at, created_at, is_active()
# ============================================

from django.contrib import admin
from django.shortcuts import render
from django.utils import timezone
from datetime import timedelta
from .models import DashboardView


@admin.register(DashboardView)
class DashboardAdmin(admin.ModelAdmin):
    """Dashboard Admin - FIXED FOR YOUR MODEL!"""
    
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
        
        # ========================================
        # USER STATISTICS
        # ========================================
        from users.models import User
        
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=now.weekday())
        month_start = today_start.replace(day=1)
        
        total_users = User.objects.count()
        users_today = User.objects.filter(date_joined__gte=today_start).count()
        users_this_week = User.objects.filter(date_joined__gte=week_start).count()
        users_this_month = User.objects.filter(date_joined__gte=month_start).count()
        active_users = User.objects.filter(last_login__gte=now - timedelta(days=7)).count()
        
        # ========================================
        # SUBSCRIPTION STATISTICS - FINAL FIX!
        # ========================================
        try:
            from tariffs.models import ClientTariff
            
            print("\n" + "="*60)
            print("🔍 SUBSCRIPTION DEBUG")
            print("="*60)
            
            all_subs = ClientTariff.objects.all()
            print(f"Total ClientTariff: {all_subs.count()}")
            
            # ========================================
            # ✅ DEBUG EACH SUBSCRIPTION
            # ========================================
            for sub in all_subs:
                print(f"\n📋 ID: {sub.id}")
                print(f"   User: {sub.user.phone_number if sub.user else 'None'}")
                
                # ✅ is_active is a METHOD
                is_active_val = sub.is_active()
                print(f"   is_active(): {is_active_val}")
                
                # ✅ expires_at field
                print(f"   expires_at: {sub.expires_at}")
                print(f"   Now: {now}")
                
                if sub.expires_at:
                    print(f"   expires_at > now: {sub.expires_at > now}")
                    should_count = is_active_val and sub.expires_at > now
                    print(f"   ✅ Should count: {should_count}")
                else:
                    print(f"   ⚠️ expires_at is None!")
            
            # ========================================
            # ✅ CORRECT QUERY
            # ========================================
            # Get all subs with expires_at > now
            valid_subs = ClientTariff.objects.filter(
                expires_at__gt=now
            )
            
            # Filter by is_active() method
            active_subscriptions = 0
            for sub in valid_subs:
                if sub.is_active():
                    active_subscriptions += 1
            
            print(f"\n🎯 FINAL COUNT: {active_subscriptions}")
            print("="*60 + "\n")
            
            # ========================================
            # OTHER STATS
            # ========================================
            
            # Expiring soon (7 days)
            expiring_subs = ClientTariff.objects.filter(
                expires_at__gt=now,
                expires_at__lte=now + timedelta(days=7)
            )
            expiring_soon = sum(1 for sub in expiring_subs if sub.is_active())
            
            # New subscriptions today
            subscriptions_today = ClientTariff.objects.filter(
                created_at__gte=today_start
            ).count()
            
            # New subscriptions this week
            subscriptions_this_week = ClientTariff.objects.filter(
                created_at__gte=week_start
            ).count()
            
            # New subscriptions this month
            subscriptions_this_month = ClientTariff.objects.filter(
                created_at__gte=month_start
            ).count()
            
        except Exception as e:
            print(f"\n🔴 ERROR: {e}")
            import traceback
            traceback.print_exc()
            
            active_subscriptions = 0
            expiring_soon = 0
            subscriptions_today = 0
            subscriptions_this_week = 0
            subscriptions_this_month = 0
        
        # ========================================
        # CONTEXT
        # ========================================
        context = {
            'title': 'Dashboard',
            'site_title': 'XANNA Dashboard',
            'site_header': 'XANNA Admin',
            
            # Users
            'total_users': total_users,
            'users_today': users_today,
            'users_this_week': users_this_week,
            'users_this_month': users_this_month,
            'active_users': active_users,
            
            # Subscriptions
            'active_subscriptions': active_subscriptions,
            'expiring_soon': expiring_soon,
            'subscriptions_today': subscriptions_today,
            'subscriptions_this_week': subscriptions_this_week,
            'subscriptions_this_month': subscriptions_this_month,
        }
        
        return render(
            request,
            'admin/dashboard/view.html',
            context
        )