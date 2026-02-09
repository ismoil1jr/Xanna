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
    



# ============================================
# users/views.py - TO'LIQ YANGILANGAN HomeAPIView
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
    HOME PAGE API - Uch xil holat
    
    GET /api/home/
    
    1. AUTH YO'Q → Landing Page (XANNA tanitish + Tarifflar)
    2. AUTH BOR + OBUNA YO'Q → Tarif sotib olish sahifa
    3. AUTH BOR + OBUNA BOR → Home Page (Motivatsiya + Kategoriyalar)
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        # ========================================
        # 1. AUTH YO'Q → LANDING PAGE
        # ========================================
        if not request.user.is_authenticated:
            return self._landing_page_response(request)
        
        # ========================================
        # 2. OBUNA TEKSHIRISH
        # ========================================
        subscription = ClientTariff.objects.filter(
            user=request.user,
            status='active',
            expires_at__gt=timezone.now()
        ).select_related('tariff').first()
        
        if not subscription:
            # AUTH BOR, OBUNA YO'Q → Tarif sotib olish
            return self._tariff_purchase_page(request)
        
        # ========================================
        # 3. AUTH BOR + OBUNA BOR → HOME PAGE
        # ========================================
        return self._home_page_response(request)
    
    # ========================================
    # LANDING PAGE (AUTH YO'Q)
    # ========================================
    def _landing_page_response(self, request):
        """
        Landing Page - XANNA tanitish
        
        Ko'rsatish kerak:
        - XANNA nima qiladi?
        - Qanday kategoriyalar bor?
        - Tarifflar
        - CTA: Ro'yxatdan o'tish kerak
        """
        
        # Kategoriyalar (preview)
        categories = Category.objects.filter(is_active=True).order_by('order')[:6]
        categories_data = []
        
        for cat in categories:
            categories_data.append({
                "id": cat.id,
                "name": cat.name_uz,
                "description": cat.description or f"{cat.name_uz} bo'yicha maslahatlar",
                "image": request.build_absolute_uri(cat.image.url) if cat.image else None,
                "icon": "🤖"  # Default icon
            })
        
        # Tarifflar
        tariffs = Tariff.objects.filter(is_active=True).order_by('price')
        tariffs_data = []
        
        for tariff in tariffs:
            tariffs_data.append({
                "id": tariff.id,
                "name": tariff.name,
                "price": tariff.price,
                "duration_days": tariff.duration_days,
                "description": f"{tariff.duration_days} kunlik obuna",
                "features": [
                    "✅ Barcha kategoriyalarga kirish",
                    "✅ Cheksiz chat",
                    "✅ Rasm yuklash",
                    "✅ Kunlik motivatsiya"
                ]
            })
        
        return Response({
            "success": True,
            "page_type": "landing",
            "is_authenticated": False,
            
            # ========================================
            # BRANDING
            # ========================================
            "branding": {
                "title": "LOOKME",
                "subtitle": "by XANNA",
                "tagline": "Sizning shaxsiy AI yordamchingiz"
            },
            
            # ========================================
            # XANNA HAQIDA
            # ========================================
            "about_xanna": {
                "title": "XANNA - Bu kim?",
                "description": "XANNA - sizning shaxsiy AI yordamchingiz. U sizga kundalik hayotingizda yordam beradi, maslahatlar beradi va motivatsiya qiladi.",
                "features": [
                    {
                        "icon": "💬",
                        "title": "24/7 Yordam",
                        "description": "XANNA har doim sizning yoningizda"
                    },
                    {
                        "icon": "🎯",
                        "title": "Shaxsiy yondashuv",
                        "description": "Sizning ehtiyojlaringizga moslashadi"
                    },
                    {
                        "icon": "🚀",
                        "title": "Ko'p kategoriya",
                        "description": "Turli sohalarda maslahat beradi"
                    },
                    {
                        "icon": "💖",
                        "title": "Kunlik motivatsiya",
                        "description": "Har kuni sizni ilhomlantiradi"
                    }
                ]
            },
            
            # ========================================
            # KATEGORIYALAR PREVIEW
            # ========================================
            "categories": {
                "title": "XANNA sizga nima yordam bera oladi?",
                "description": "Turli sohalarda professional maslahatlar",
                "items": categories_data
            },
            
            # ========================================
            # TARIFFLAR
            # ========================================
            "tariffs": {
                "title": "Obuna bo'ling",
                "description": "XANNA bilan har kuni o'sib boring",
                "items": tariffs_data
            },
            
            # ========================================
            # CTA
            # ========================================
            "cta": {
                "title": "Bugun XANNA bilan boshlang!",
                "description": "Ro'yxatdan o'tib, obuna bo'ling",
                "primary_button": {
                    "text": "Ro'yxatdan o'tish",
                    "action": "register",
                    "link": "/register"
                },
                "secondary_button": {
                    "text": "Kirish",
                    "action": "login",
                    "link": "/login"
                }
            },
            
            # ========================================
            # OGOHLANTIRISH
            # ========================================
            "auth_required_message": "⚠️ XANNA bilan gaplashish uchun avval ro'yxatdan o'tishingiz va obuna sotib olishingiz kerak."
        })
    
    # ========================================
    # TARIF SOTIB OLISH SAHIFA (AUTH BOR, OBUNA YO'Q)
    # ========================================
    def _tariff_purchase_page(self, request):
        """
        Auth bor, lekin obuna yo'q
        
        Ko'rsatish:
        - User ma'lumotlari
        - "Obuna sotib oling" xabari
        - Tarifflar
        """
        user = request.user
        
        # Tarifflar
        tariffs = Tariff.objects.filter(is_active=True).order_by('price')
        tariffs_data = []
        
        for tariff in tariffs:
            tariffs_data.append({
                "id": tariff.id,
                "name": tariff.name,
                "price": tariff.price,
                "duration_days": tariff.duration_days,
                "description": f"{tariff.duration_days} kunlik obuna",
                "purchase_url": f"/api/tariffs/{tariff.id}/purchase/",
                "features": [
                    "✅ Barcha kategoriyalarga kirish",
                    "✅ Cheksiz chat",
                    "✅ Rasm yuklash",
                    "✅ Kunlik motivatsiya"
                ]
            })
        
        # Kategoriyalar preview (nima olishini ko'rsatish)
        categories = Category.objects.filter(is_active=True).order_by('order')
        categories_preview = []
        
        for cat in categories:
            categories_preview.append({
                "id": cat.id,
                "name": cat.name_uz,
                "description": cat.description,
                "image": request.build_absolute_uri(cat.image.url) if cat.image else None,
                "locked": True  # ← Ochilmagan
            })
        
        return Response({
            "success": True,
            "page_type": "subscription_required",
            "is_authenticated": True,
            "has_subscription": False,
            
            # User
            "user": {
                "id": user.id,
                "name": user.first_name or user.get_full_name(),
                "full_name": user.get_full_name(),
                "phone": user.phone_number,
                "email": user.email,
                "profile_image": request.build_absolute_uri(user.profile_image.url) if user.profile_image else None,
            },
            
            # Ogohlantirish
            "message": {
                "title": "🔒 Obuna sotib oling",
                "description": "XANNA bilan gaplashish uchun obuna sotib olishingiz kerak.",
                "icon": "🔒"
            },
            
            # Tarifflar
            "tariffs": {
                "title": "Tarif tanlang",
                "description": "O'zingizga mos tarifni tanlang va XANNA bilan ishlashni boshlang",
                "items": tariffs_data
            },
            
            # Kategoriyalar preview (locked)
            "categories_preview": {
                "title": "Obuna bo'lganingizdan keyin ochiladi",
                "description": "Barcha kategoriyalarga kirish imkoniyati",
                "items": categories_preview
            }
        })
    
    # ========================================
    # HOME PAGE (AUTH BOR, OBUNA BOR)
    # ========================================
    def _home_page_response(self, request):
        """
        To'liq Home Page - Obuna bor
        
        Ko'rsatish:
        - Kunlik motivatsiya
        - Barcha kategoriyalar
        - Obuna holati
        """
        user = request.user
        
        # ========================================
        # OBUNA MA'LUMOTLARI
        # ========================================
        subscription = ClientTariff.objects.filter(
            user=user,
            status='active',
            expires_at__gt=timezone.now()
        ).select_related('tariff').first()
        
        days_remaining = (subscription.expires_at - timezone.now()).days
        
        subscription_data = {
            "tariff_name": subscription.tariff.name,
            "price": subscription.tariff.price,
            "expires_at": subscription.expires_at.strftime('%d.%m.%Y %H:%M'),
            "days_remaining": max(days_remaining, 0),
            "is_active": True,
            "status_color": "#28a745" if days_remaining > 7 else "#fd7e14" if days_remaining > 3 else "#dc3545"
        }
        
        # ========================================
        # KUNLIK MOTIVATSIYA
        # ========================================
        motivation = self._get_or_create_motivation(user)
        
        motivation_data = {
            "text": motivation.text,
            "created_at": motivation.created_at.strftime('%d.%m.%Y %H:%M'),
            "expires_at": motivation.expires_at.strftime('%H:%M'),
            "expires_in_hours": round((motivation.expires_at - timezone.now()).total_seconds() / 3600, 1),
            "is_expired": motivation.is_expired(),
            "refresh_url": "/api/ai/refresh-motivation/"
        }
        
        # ========================================
        # KATEGORIYALAR (Admin paneldan qo'shilgan)
        # ========================================
        categories = Category.objects.filter(is_active=True).order_by('order')
        categories_data = []
        
        for cat in categories:
            categories_data.append({
                "id": cat.id,
                "name": cat.name_uz,
                "name_en": cat.name,
                "description": cat.description,
                "image": request.build_absolute_uri(cat.image.url) if cat.image else None,
                "chat_url": f"/api/ai/quick-chat/{cat.id}/",  # ← Yangi chat
                "locked": False  # ← Ochiq
            })
        
        # ========================================
        # USER MA'LUMOTLARI
        # ========================================
        user_data = {
            "id": user.id,
            "name": user.first_name or user.get_full_name(),
            "full_name": user.get_full_name(),
            "phone": user.phone_number,
            "email": user.email,
            "profile_image": request.build_absolute_uri(user.profile_image.url) if user.profile_image else None,
            "gender": user.gender,
            "birth_date": user.birth_date.strftime('%d.%m.%Y') if user.birth_date else None,
            "age": user.age if hasattr(user, 'age') else None,
        }
        
        # ========================================
        # RESPONSE
        # ========================================
        return Response({
            "success": True,
            "page_type": "home",
            "is_authenticated": True,
            "has_subscription": True,
            
            # Branding
            "branding": {
                "title": "LOOKME",
                "subtitle": f"by {user.first_name or 'User'}"
            },
            
            # User
            "user": user_data,
            
            # Obuna
            "subscription": subscription_data,
            
            # Kunlik motivatsiya
            "motivation": motivation_data,
            
            # Quote
            "quote": {
                "text": "Sizning kuningiz yorgin bo'lsin ✨",
                "author": f"by {user.first_name or 'XANNA'}"
            },
            
            # KATEGORIYALAR (Barchasi!)
            "categories": {
                "title": "XANNA sizga qanday yordam bera oladi?",
                "description": "Kerakli kategoriyani tanlang va chatni boshlang",
                "items": categories_data
            },
            
            # Info
            "info": {
                "text": "💡 Har bir kategoriyada yangi chat boshlanadi. Chat history saqlanmaydi.",
                "icon": "💡"
            }
        })
    
    # ========================================
    # HELPER - MOTIVATSIYA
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
        """AI motivatsiya generatsiya"""
        ai_service = get_ai_service()
        user_name = user.first_name or user.get_full_name()
        
        system_prompt = f"""
Sen professional life coach va motivatorsan.

FOYDALANUVCHI: {user_name}
JINSI: {"Ayol" if user.gender == "female" else "Erkak" if user.gender else "Noma'lum"}

VAZIFA:
- 2-3 jumladan iborat QISQA motivatsion matn yoz
- Juda SHAXSIY va SAMIMIY bo'lsin
- Foydalanuvchini o'z nomi bilan chaqir
- Emoji ishlatma!
- O'ZBEK tilida!

NAMUNA:
"{user_name}, bugun sen ajoyib narsalarga qodirsan. Senga ishonaman!"
"""
        
        try:
            response = ai_service.ask(
                message="Bugun uchun motivatsion matn yoz",
                system_prompt=system_prompt
            )
            return response.strip()
        except:
            return f"{user_name}, bugun sen ajoyib narsalarga qodirsan! 💫"