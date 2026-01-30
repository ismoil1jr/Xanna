# ============================================
# users/views.py
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from tariffs.models import Tariff, ClientTariff
from ai.models import Category

from .serializers import (
    RegisterSerializer, 
    MeSerializer, 
    ProfileUpdateSerializer,
    ChangePasswordSerializer
)


# ============================================
# AUTH
# ============================================

class RegisterAPIView(APIView):
    """
    RO'YXATDAN O'TISH
    
    POST /api/register/
    
    Body:
    {
        "first_name": "Ism",
        "last_name": "Familiya",
        "phone_number": "+998901234567",
        "email": "email@example.com",  // ixtiyoriy
        "password1": "parol123",
        "password2": "parol123"
    }
    
    Response:
    {
        "success": true,
        "message": "Ro'yxatdan o'tish muvaffaqiyatli!",
        "user": {
            "id": 1,
            "phone_number": "+998901234567",
            "full_name": "Ism Familiya"
        }
    }
    """
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response({
            "success": True,
            "message": "Ro'yxatdan o'tish muvaffaqiyatli!",
            "user": {
                "id": user.id,
                "phone_number": user.phone_number,
                "full_name": user.get_full_name()
            }
        }, status=status.HTTP_201_CREATED)


class LogoutAPIView(APIView):
    """
    LOGOUT - Tizimdan chiqish
    
    POST /api/logout/
    
    Body:
    {
        "refresh": "refresh_token_here"
    }
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            
            if not refresh_token:
                return Response({
                    "success": False,
                    "error": "Refresh token kerak"
                }, status=status.HTTP_400_BAD_REQUEST)
            
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            return Response({
                "success": True,
                "message": "Tizimdan muvaffaqiyatli chiqdingiz"
            })
            
        except Exception as e:
            return Response({
                "success": False,
                "error": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


# ============================================
# PROFILE
# ============================================

class MeAPIView(APIView):
    """
    PROFIL
    
    GET /api/me/ - Profilni ko'rish
    
    PATCH /api/me/ - Profilni yangilash
    Yangilash mumkin:
    - first_name
    - last_name
    - email
    - birth_date (format: YYYY-MM-DD)
    - gender (male/female)
    - language (uz/ru/en)
    - profile_image (file)
    """
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request):
        """Profilni ko'rish"""
        serializer = MeSerializer(request.user)
        return Response({
            "success": True,
            "user": serializer.data
        })

    def patch(self, request):
        """Profilni yangilash"""
        # Eski rasmni saqlash (yangi rasm kelsa o'chirish uchun)
        old_image = request.user.profile_image
        
        serializer = ProfileUpdateSerializer(
            request.user,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        
        # Agar yangi rasm yuklansa, eskisini o'chirish
        if 'profile_image' in request.data and old_image:
            old_image.delete(save=False)
        
        serializer.save()
        
        return Response({
            "success": True,
            "message": "Profil yangilandi",
            "user": MeSerializer(request.user).data
        })


# ============================================
# PROFILE IMAGE
# ============================================

class ProfileImageUploadView(APIView):
    """
    RASM YUKLASH
    
    POST /api/me/image/
    
    Body: form-data
    {
        "image": <file>
    }
    """
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    
    def post(self, request):
        # Rasmni olish
        image = request.FILES.get('image') or request.FILES.get('profile_image')
        
        if not image:
            return Response({
                "success": False,
                "error": "Rasm yuklanmadi"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Hajm tekshirish (max 5MB)
        if image.size > 5 * 1024 * 1024:
            return Response({
                "success": False,
                "error": "Rasm hajmi 5MB dan oshmasligi kerak"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Format tekshirish
        allowed_types = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
        if image.content_type not in allowed_types:
            return Response({
                "success": False,
                "error": "Faqat JPG, PNG, WEBP formatlar qabul qilinadi"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Eski rasmni o'chirish
        if request.user.profile_image:
            request.user.profile_image.delete(save=False)
        
        # Yangi rasm saqlash
        request.user.profile_image = image
        request.user.save(update_fields=['profile_image'])
        
        return Response({
            "success": True,
            "message": "Rasm yuklandi",
            "profile_image": request.build_absolute_uri(request.user.profile_image.url)
        })


class ProfileImageDeleteView(APIView):
    """
    RASMNI O'CHIRISH
    
    DELETE /api/me/image/delete/
    """
    permission_classes = [IsAuthenticated]
    
    def delete(self, request):
        if request.user.profile_image:
            request.user.profile_image.delete(save=True)
            return Response({
                "success": True,
                "message": "Rasm o'chirildi"
            })
        
        return Response({
            "success": False,
            "error": "Rasm mavjud emas"
        }, status=status.HTTP_400_BAD_REQUEST)


# ============================================
# PASSWORD
# ============================================

class ChangePasswordView(APIView):
    """
    PAROLNI O'ZGARTIRISH
    
    POST /api/me/change-password/
    
    Body:
    {
        "old_password": "eski_parol",
        "new_password1": "yangi_parol",
        "new_password2": "yangi_parol"
    }
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        
        # Parolni o'zgartirish
        request.user.set_password(serializer.validated_data['new_password1'])
        request.user.save(update_fields=['password'])
        
        return Response({
            "success": True,
            "message": "Parol muvaffaqiyatli o'zgartirildi. Qaytadan login qiling."
        })


# ============================================
# ACCOUNT
# ============================================

class AccountDeactivateView(APIView):
    """
    AKKAUNTNI DEAKTIVATSIYA QILISH
    
    POST /api/me/deactivate/
    
    User qaytadan login qila olmaydi, lekin ma'lumotlar saqlanadi.
    Admin qayta faollashtirishi mumkin.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user = request.user
        user.is_active = False
        user.save(update_fields=['is_active'])
        
        return Response({
            "success": True,
            "message": "Akkaunt deaktivatsiya qilindi. Qayta tiklash uchun admin bilan bog'laning."
        })


class AccountDeleteView(APIView):
    """
    AKKAUNTNI BUTUNLAY O'CHIRISH
    
    DELETE /api/me/delete/
    
    Body:
    {
        "password": "parol"  // tasdiqlash uchun
    }
    
    ⚠️ DIQQAT: Bu qaytarib bo'lmaydi!
    """
    permission_classes = [IsAuthenticated]
    
    def delete(self, request):
        password = request.data.get('password')
        
        if not password:
            return Response({
                "success": False,
                "error": "Parolni kiriting"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not request.user.check_password(password):
            return Response({
                "success": False,
                "error": "Parol noto'g'ri"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Profil rasmini o'chirish
        if request.user.profile_image:
            request.user.profile_image.delete(save=False)
        
        # Userni o'chirish
        user_id = request.user.id
        request.user.delete()
        
        return Response({
            "success": True,
            "message": "Akkaunt butunlay o'chirildi",
            "deleted_user_id": user_id
        })
    



class HomeAPIView(APIView):
    """
    HOME PAGE API
    
    GET /
    GET /api/home/
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        # Tariflar
        tariffs_qs = Tariff.objects.filter(is_active=True)
        tariffs = []
        for t in tariffs_qs:
            tariffs.append({
                'id': t.id,
                'name': t.name,
                'price': t.price,
                'duration_days': t.duration_days,
                'purchase_url': f'/tariffs/{t.id}/purchase/',
            })
        
        # User login qilmaganmi
        if not request.user.is_authenticated:
            return Response({
                "success": True,
                "is_authenticated": False,
                "has_subscription": False,
                "message": "Iltimos, ro'yxatdan o'ting yoki login qiling",
                "tariffs": tariffs,
            })
        
        # User login qilgan - obunani tekshirish
        subscription = ClientTariff.objects.filter(
            user=request.user,
            status='active',
            expires_at__gt=timezone.now()
        ).select_related('tariff').first()
        
        # User ma'lumotlari
        user_data = {
            "id": request.user.id,
            "name": request.user.get_full_name() or request.user.first_name,
            "phone": request.user.phone_number,
            "email": request.user.email,
            "profile_image": request.build_absolute_uri(request.user.profile_image.url) if request.user.profile_image else None,
        }
        
        if not subscription:
            # Obuna yo'q - tarif sotib olish kerak
            return Response({
                "success": True,
                "is_authenticated": True,
                "has_subscription": False,
                "message": "Davom etish uchun tarif tanlang",
                "user": user_data,
                "tariffs": tariffs,
            })
        
        # Obuna bor - Home content
        days_remaining = (subscription.expires_at - timezone.now()).days
        
        # AI Kategoriyalar (ai app dan)
        categories = list(Category.objects.filter(is_active=True).values(
            'id', 'name', 'name_uz', 'description', 'image', 'order'
        ))
        
        # Kunlik tavsiyalar
        daily_tips = [
            {"icon": "❤️", "text": "Bugun sen juda nafis ko'rinyapsan."},
            {"icon": "🎨", "text": "Ranglar senga yarashibdi, biroz ochroq kiyim seni yanada ishonchli ko'rsatadi."},
            {"icon": "💊", "text": "Bugun D vitamini ichishni unutmang."},
            {"icon": "🚶", "text": "Kechqurun 15 daqiqa sayr kayfiyatingni ko'taradi."},
        ]
        
        return Response({
            "success": True,
            "is_authenticated": True,
            "has_subscription": True,
            "user": user_data,
            "subscription": {
                "tariff_name": subscription.tariff.name,
                "expires_at": subscription.expires_at,
                "days_remaining": max(days_remaining, 0),
            },
            "daily_quote": {
                "text": "Bugun o'zingni tanla. Chunki sen bunga loyiqsan.",
                "author": "by XANNA"
            },
            "daily_tips": daily_tips,
            "categories": categories,
        })
    

