from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.utils import timezone
from .models import FCMToken, BirthdayWish


class FCMTokenView(APIView):
    """
    POST /api/birthday/fcm-token/  — FCM token saqlash
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        token = request.data.get('token', '').strip()
        if not token:
            return Response({'success': False, 'error': 'Token bo\'sh'}, status=400)

        FCMToken.objects.get_or_create(user=request.user, token=token)
        return Response({'success': True})


class BirthdayCheckView(APIView):
    """
    GET /api/birthday/check/  — bugun tug'ilgan kuni bormi?
    Frontend bu endpointni user kirganida chaqiradi
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user  = request.user
        today = timezone.now().date()

        if not user.birth_date:
            return Response({'is_birthday': False})

        is_birthday = (
            user.birth_date.month == today.month and
            user.birth_date.day   == today.day
        )

        if not is_birthday:
            return Response({'is_birthday': False})

        # Bu yil allaqachon tabriklangan bo'lsa qaytarmaymiz
        already_shown = BirthdayWish.objects.filter(
            user=user, year=today.year
        ).exists()

        if already_shown:
            return Response({'is_birthday': False})

        # Tabriklash shablonlaridan birini tanlash
        import random
        name = user.get_full_name() or 'Aziz foydalanuvchi'
        templates = [
            f"🎂 Hurmatli {name}! Bugun sizning tug'ilgan kuningiz! XANNA jamoasi sizni chin dildan tabrikleydi! Hayotingiz go'zal, sog'lig'ingiz mustahkam bo'lsin! 🌸",
            f"🎉 {name}, tug'ilgan kun muborak! Bugun siz uchun eng ajoyib kun bo'lsin. XANNA har doim yoningizda! 💕",
            f"✨ Aziz {name}! Tug'ilgan kuningiz qutlug' bo'lsin! Barcha orzularingiz ushalsin, hayotingiz baxt va sevinchga to'lsin! 🎀",
            f"🌷 {name}! Bugun sizning bayramingiz — tug'ilgan kun! XANNA sizi sevadi va doim qo'llab-quvvatlaydi! Baxtli bo'ling! 🎊",
            f"🥳 Tug'ilgan kun bilan, {name}! Siz ajoyib insonsiz. Bugun faqat yaxshi narsalar bo'lsin! XANNA jamoasidan 💝",
        ]
        message = random.choice(templates)

        # DB ga saqlash
        BirthdayWish.objects.create(
            user=user, message=message, year=today.year
        )

        return Response({
            'is_birthday': True,
            'message':     message,
            'name':        name,
        })