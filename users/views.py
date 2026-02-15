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

from ai.models import Category, DailyMotivation
from ai.ai_client import get_ai_service
from datetime import timedelta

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
    RO'YXATDAN O'TISH + AUTO-LOGIN
    
    POST /api/register/
    
    Body:
    {
        "first_name": "Sabina",
        "last_name": "Muzaffarova",
        "phone_number": "+998995554458",
        "email": "sabi@example.com",
        "password1": "parol123",
        "password2": "parol123"
    }
    
    Response:
    {
        "success": true,
        "message": "Ro'yxatdan o'tish muvaffaqiyatli!",
        "user": {
            "id": 3,
            "phone_number": "+998995554458",
            "full_name": "Sabina Muzaffarova",
            "first_name": "Sabina",
            "last_name": "Muzaffarova"
        },
        "tokens": {
            "access": "eyJhbGc...",  ← AUTO-LOGIN!
            "refresh": "eyJhbGc..."
        }
    }
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        # Validate
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Create user
        user = serializer.save()
        
        # ✅ AUTO-LOGIN: Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            "success": True,
            "message": "Ro'yxatdan o'tish muvaffaqiyatli!",
            
            # User info
            "user": {
                "id": user.id,
                "phone_number": user.phone_number,
                "full_name": user.get_full_name(),
                "first_name": user.first_name,
                "last_name": user.last_name,
            },
            
            # ✅ JWT TOKENS (No need to login!)
            "tokens": {
                "access": str(refresh.access_token),
                "refresh": str(refresh)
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
        "confirm": true
    }
    
    ⚠️ DIQQAT: 
    - Parol talab qilinmaydi
    - Faqat tasdiqlash kerak
    - Bu amal qaytarib bo'lmaydi!
    - Barcha ma'lumotlar o'chiriladi
    """
    permission_classes = [IsAuthenticated]
    
    def delete(self, request):
        # Tasdiqlash
        confirm = request.data.get('confirm')
        
        if not confirm or confirm != True:
            return Response({
                "success": False,
                "error": "Akkauntni o'chirishni tasdiqlang",
                "help": "Body: {\"confirm\": true}"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = request.user
        
        # Ma'lumotlarni saqlash (response uchun)
        deleted_user_info = {
            "id": user.id,
            "phone_number": user.phone_number,
            "full_name": user.get_full_name(),
            "email": user.email or None,
            "date_joined": user.date_joined.strftime('%d.%m.%Y'),
        }
        
        # Profil rasmini o'chirish
        if user.profile_image:
            try:
                user.profile_image.delete(save=False)
                print(f"✅ Profile image deleted: {user.id}")
            except Exception as e:
                print(f"⚠️ Error deleting profile image: {e}")
        
        # Userni o'chirish
        try:
            user.delete()
            print(f"✅ User deleted: {deleted_user_info['phone_number']}")
            
            return Response({
                "success": True,
                "message": "Akkaunt butunlay o'chirildi",
                "deleted_user": deleted_user_info
            })
            
        except Exception as e:
            print(f"❌ Error deleting user: {e}")
            return Response({
                "success": False,
                "error": f"Xatolik: {str(e)}"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




# ============================================
# users/views.py - SODDA HOME API
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils import timezone
from datetime import timedelta

from tariffs.models import Tariff, ClientTariff
from ai.models import Category, DailyMotivation
from ai.ai_client import get_ai_service


class HomeAPIView(APIView):
    """
    HOME PAGE API
    
    GET /
    
    3 xil holat:
    1. AUTH YO'Q → {is_authenticated: false}
    2. AUTH BOR + OBUNA YO'Q → {has_subscription: false, tariffs: [...]}
    3. AUTH BOR + OBUNA BOR → {has_subscription: true, categories: [...], motivation: {...}}
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        # AUTH YO'Q
        if not request.user.is_authenticated:
            return Response({
                "success": True,
                "is_authenticated": False,
                "has_subscription": False,
                "page_type": "landing"
            })
        
        # OBUNA TEKSHIRISH
        subscription = ClientTariff.objects.filter(
            user=request.user,
            status='active',
            expires_at__gt=timezone.now()
        ).select_related('tariff').first()
        
        # ========================================
        # OBUNA YO'Q → TARIF LIST
        # ========================================
        if not subscription:
            tariffs = Tariff.objects.filter(is_active=True).order_by('price')
            tariffs_data = []
            
            for t in tariffs:
                tariffs_data.append({
                    "id": t.id,
                    "name": t.name,
                    "name_uz": t.name_uz,
                    "price": int(t.price),  # ✅ So'mda (47000)
                    "price_formatted": f"{int(t.price):,} so'm".replace(',', ' '),  # ✅ "47 000 so'm"
                    "duration_days": t.duration_days,
                    "duration_text": f"{t.duration_days} kun",
                    
                    # Features
                    "features": [
                        "✅ Barcha kategoriyalarga kirish",
                        "✅ Cheksiz chat",
                        "✅ Rasm yuklash va tahlil",
                        "✅ Kunlik motivatsiya",
                        "✅ Story yuklash"
                    ],
                    
                    # URL
                    "purchase_url": f"/api/tariffs/{t.id}/purchase/"
                })
            
            return Response({
                "success": True,
                "is_authenticated": True,
                "has_subscription": False,
                "page_type": "subscription_required",
                
                "user": {
                    "name": request.user.first_name or request.user.get_full_name(),
                    "phone": request.user.phone_number,
                },
                
                "message": {
                    "title": "🔒 Obuna sotib oling",
                    "text": "XANNA bilan gaplashish uchun obuna kerak"
                },
                
                "tariffs": tariffs_data
            })

        
        # ========================================
        # CASE B: OBUNA BOR
        # ========================================
        
        # Obuna ma'lumotlari
        days_remaining = (subscription.expires_at - timezone.now()).days
        
        subscription_data = {
            "tariff_name": subscription.tariff.name,
            "expires_at": subscription.expires_at.strftime('%d.%m.%Y'),
            "days_remaining": max(days_remaining, 0)
        }
        
        # Motivatsiya
        motivation = self._get_or_create_motivation(request.user)
        
        motivation_data = {
            "text": motivation.text,
            "expires_in_hours": round((motivation.expires_at - timezone.now()).total_seconds() / 3600, 1)
        }
        
        # Kategoriyalar
        categories = Category.objects.filter(is_active=True).order_by('order')
        categories_data = [
            {
                "id": cat.id,
                "name": cat.name_uz,
                "image": request.build_absolute_uri(cat.image.url) if cat.image else None,
                "chat_url": f"/api/ai/quick-chat/{cat.id}/"
            }
            for cat in categories
        ]
        
        # User
        user_data = {
            "name": request.user.first_name or request.user.get_full_name(),
            "full_name": request.user.get_full_name(),
            "phone": request.user.phone_number,
            "profile_image": request.build_absolute_uri(request.user.profile_image.url) if request.user.profile_image else None
        }
        
        return Response({
            "success": True,
            "is_authenticated": True,
            "has_subscription": True,
            "page_type": "home",
            
            # User
            "user": user_data,
            
            # Obuna
            "subscription": subscription_data,
            
            # Motivatsiya
            "motivation": motivation_data,
            
            # Kategoriyalar
            "categories": categories_data
        })
    
    # ========================================
    # HELPER
    # ========================================
    def _get_or_create_motivation(self, user):
        """Motivatsiya olish/yaratish"""
        try:
            motivation = DailyMotivation.objects.get(user=user)
            
            if motivation.is_expired():
                new_text = self._generate_motivation(user)
                motivation.text = new_text
                motivation.expires_at = timezone.now() + timedelta(hours=5)
                motivation.save()
            
            return motivation
            
        except DailyMotivation.DoesNotExist:
            new_text = self._generate_motivation(user)
            
            return DailyMotivation.objects.create(
                user=user,
                text=new_text,
                expires_at=timezone.now() + timedelta(hours=5)
            )
    
    def _generate_motivation(self, user):
        """AI motivatsiya"""
        ai_service = get_ai_service()
        user_name = user.first_name or user.get_full_name()
        
        system_prompt = f"""
Sen professional motivatorsan.

FOYDALANUVCHI: {user_name}

VAZIFA:
- 2 jumladan iborat QISQA motivatsion matn yoz
- SHAXSIY va SAMIMIY bo'lsin
- Emoji ishlat ammo kam!
- O'ZBEK tilida!
"""
        
        try:
            response = ai_service.ask(
                message="Bugun uchun motivatsion matn yoz",
                system_prompt=system_prompt
            )
            return response.strip()
        except:
            return f"{user_name}, bugun sen ajoyib narsalarga qodirsan!"