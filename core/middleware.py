# core/middleware.py
from django.utils import timezone
from tariffs.models import ClientTariff
from rest_framework.response import Response

class SubscriptionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Faqat AI endpointlarga tekshirish
        if request.path.startswith('/api/ai/') and request.user.is_authenticated:
            active_sub = ClientTariff.objects.filter(
                user=request.user,
                status="active",
                expires_at__gt=timezone.now()
            ).exists()
            
            if not active_sub:
                return Response({
                    "error": "Obuna kerak"
                }, status=403)
        
        return self.get_response(request)