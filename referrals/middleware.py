# ============================================
# referrals/middleware.py
# Automatically track referral clicks
# ============================================

from .models import Blogger, ReferralClick


class ReferralTrackingMiddleware:
    """
    Track referral clicks automatically
    Saves ref code to session
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Check if URL has ?ref=CODE
        ref_code = request.GET.get('ref')
        
        if ref_code:
            try:
                # Find blogger
                blogger = Blogger.objects.get(code=ref_code, is_active=True)
                
                # Save to session (lasts 30 days)
                request.session['referral_code'] = ref_code
                request.session.set_expiry(30 * 24 * 60 * 60)  # 30 days
                
                # Track click
                ReferralClick.objects.create(
                    blogger=blogger,
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')[:500]
                )
                
                print(f"✅ Referral tracked: {ref_code}")
                
            except Blogger.DoesNotExist:
                print(f"❌ Invalid referral code: {ref_code}")
        
        response = self.get_response(request)
        return response
    
    def get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip