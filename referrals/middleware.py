# ============================================
# referrals/middleware.py
# ============================================
from .models import Blogger, ReferralClick
from django.http import HttpResponseRedirect

class ReferralTrackingMiddleware:
    """Track referral clicks"""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ref_code = request.GET.get('ref')
        if ref_code:
            try:
                blogger = Blogger.objects.get(code=ref_code, is_active=True)
                request.session['referral_code'] = ref_code
                request.session.set_expiry(30 * 24 * 60 * 60)
                ip = self.get_client_ip(request)
                from django.utils import timezone
                from datetime import timedelta
                recent_click = ReferralClick.objects.filter(
                    blogger=blogger,
                    ip_address=ip,
                    created_at__gte=timezone.now() - timedelta(minutes=5)
                ).exists()
                if not recent_click:
                    ReferralClick.objects.create(
                        blogger=blogger,
                        ip_address=ip,
                        user_agent=request.META.get('HTTP_USER_AGENT', '')[:500]
                    )
                    print(f"✅ Click tracked: {ref_code}")

                # ✅ GET so'rovda frontend ga redirect
                if request.method == 'GET':
                    from django.shortcuts import render
                    from django.http import HttpResponse
                    return HttpResponse(open('/var/www/xannaweb/dist/index.html').read(), content_type='text/html')
            except Blogger.DoesNotExist:
                print(f"❌ Invalid code: {ref_code}")

        response = self.get_response(request)
        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
