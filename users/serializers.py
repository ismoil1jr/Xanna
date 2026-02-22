# ============================================
# users/serializers.py
# ============================================
from rest_framework import serializers
from django.utils import timezone
from .models import User, Kontent
from tariffs.utils import get_active_subscription
import re
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q


class RegisterSerializer(serializers.Serializer):
    """
    Ro'yxatdan o'tish
    
    POST /register/
    """
    first_name = serializers.CharField(
        max_length=100,
        required=True,
        label="Ism"
    )
    last_name = serializers.CharField(
        max_length=100,
        required=True,
        label="Familiya"
    )
    phone_number = serializers.CharField(
        max_length=20,
        required=True,  # MAJBURIY!
        label="Telefon raqam",
        help_text="Format: +998XXXXXXXXX"
    )
    email = serializers.EmailField(
        max_length=255,
        required=False,  # Ixtiyoriy
        allow_blank=True,
        allow_null=True
    )
    password1 = serializers.CharField(
        write_only=True, 
        min_length=6,
        required=True,
        help_text="Kamida 6 ta belgi"
    )
    password2 = serializers.CharField(
        write_only=True, 
        min_length=6,
        required=True
    )

    def validate_phone_number(self, value):
        """Telefon raqam validatsiyasi"""
        if not value:
            raise serializers.ValidationError(
                "Telefon raqam kiritilishi shart"
            )
        
        # Bo'sh joy va tire olib tashlash
        value = value.replace(" ", "").replace("-", "")
        
        # Format tekshirish
        if not re.match(r'^\+998\d{9}$', value):
            raise serializers.ValidationError(
                "Telefon raqam +998XXXXXXXXX formatida bo'lishi kerak"
            )
        
        # Mavjudligini tekshirish
        if User.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError(
                "Bu telefon raqam allaqachon ro'yxatdan o'tgan"
            )
        
        return value
    
    def validate_email(self, value):
        """Email validatsiyasi (ixtiyoriy)"""
        if value:
            if User.objects.filter(email=value).exists():
                raise serializers.ValidationError(
                    "Bu email allaqachon ro'yxatdan o'tgan"
                )
        return value
    
    def validate_password1(self, value):
        """Parol validatsiyasi"""
        if len(value) < 6:
            raise serializers.ValidationError(
                "Parol kamida 6 ta belgidan iborat bo'lishi kerak"
            )
        return value

    def validate(self, attrs):
        """Parollar mosligini tekshirish"""
        if attrs["password1"] != attrs["password2"]:
            raise serializers.ValidationError({
                "password2": "Parollar mos kelmadi"
            })
        return attrs

    def create(self, validated_data):
        """Yangi user yaratish"""
        password = validated_data.pop("password1")
        validated_data.pop("password2")

        user = User(
            first_name=validated_data["first_name"],
            last_name=validated_data["last_name"],
            phone_number=validated_data["phone_number"],
            email=validated_data.get("email") or None,
        )
        user.set_password(password)
        user.save()
        return user

class ProfileUpdateSerializer(serializers.ModelSerializer):
    """
    Profilni yangilash
    
    PATCH /api/me/
    
    Yangilash mumkin:
    - first_name
    - last_name
    - email
    - birth_date
    - gender
    - language
    - profile_image
    """
    class Meta:
        model = User
        fields = (
            "first_name", 
            "last_name", 
            "email", 
            "birth_date", 
            "gender", 
            "language",
            "profile_image",
        )
    
    def validate_birth_date(self, value):
        """Tug'ilgan kun validatsiyasi"""
        if value:
            from datetime import date
            if value > date.today():
                raise serializers.ValidationError(
                    "Tug'ilgan kun kelajakda bo'lishi mumkin emas"
                )
            
            # 100 yoshdan katta bo'lmasligi
            age = date.today().year - value.year
            if age > 100:
                raise serializers.ValidationError(
                    "Noto'g'ri tug'ilgan kun"
                )
        return value
    
    def validate_profile_image(self, value):
        """Rasm validatsiyasi"""
        if value:
            # Hajm tekshirish (max 5MB)
            if value.size > 5 * 1024 * 1024:
                raise serializers.ValidationError(
                    "Rasm hajmi 5MB dan oshmasligi kerak"
                )
            
            # Format tekshirish
            allowed_types = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
            if value.content_type not in allowed_types:
                raise serializers.ValidationError(
                    "Faqat JPG, PNG, WEBP formatlar qabul qilinadi"
                )
        return value


class MeSerializer(serializers.ModelSerializer):
    """
    User profil ma'lumotlari
    
    GET /api/me/
    """
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    age = serializers.IntegerField(read_only=True)
    has_subscription = serializers.SerializerMethodField()
    subscription_info = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            # Asosiy
            "id",
            "phone_number",
            "email",
            
            # Ism
            "first_name",
            "last_name",
            "full_name",
            
            # Profil
            "profile_image",
            "gender",
            "birth_date",
            "age",
            "language",
            
            # Status
            "is_active",
            
            # Vaqt
            "date_joined",
            
            # Obuna
            "has_subscription",
            "subscription_info",
        )

    def get_has_subscription(self, obj):
        """Obuna bormi?"""
        return get_active_subscription(obj) is not None

    def get_subscription_info(self, obj):
        """Obuna ma'lumotlari"""
        subscription = get_active_subscription(obj)
        
        if not subscription:
            return None
        
        days_remaining = (subscription.expires_at - timezone.now()).days
        
        return {
            "tariff_name": subscription.tariff.name,
            "expires_at": subscription.expires_at,
            "days_remaining": max(days_remaining, 0),
        }


class ChangePasswordSerializer(serializers.Serializer):
    """
    Parolni o'zgartirish
    
    POST /api/me/change-password/
    """
    old_password = serializers.CharField(write_only=True)
    new_password1 = serializers.CharField(write_only=True, min_length=6)
    new_password2 = serializers.CharField(write_only=True, min_length=6)
    
    def validate_old_password(self, value):
        """Joriy parolni tekshirish"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Joriy parol noto'g'ri")
        return value
    
    def validate_new_password1(self, value):
        """Yangi parol validatsiyasi"""
        if value.isdigit():
            raise serializers.ValidationError(
                "Parol faqat raqamlardan iborat bo'lmasligi kerak"
            )
        return value
    
    def validate(self, attrs):
        """Yangi parollar mosligini tekshirish"""
        if attrs['new_password1'] != attrs['new_password2']:
            raise serializers.ValidationError({
                "new_password": "Yangi parollar mos kelmadi"
            })
        return attrs
    


# ============================================
# users/serializers.py - KONTENT SERIALIZER (SINGLE FILE)
# ============================================

# ... (existing serializers)


# ============================================
# KONTENT SERIALIZER
# ============================================

class KontentSerializer(serializers.ModelSerializer):
    """
    Kontent serializer
    
    Automatically detects if media is image or video
    """
    media_url = serializers.SerializerMethodField()
    media_type = serializers.CharField(read_only=True)  # 'image' or 'video'
    created_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Kontent
        fields = (
            'id',
            'title',
            'description',
            'media_url',
            'media_type',  # ✅ 'image' or 'video'
            'telegram_link',
            'instagram_link',
            'youtube_link',
            'created_at',
            'created_display',
        )
    
    def get_media_url(self, obj):
        """Full media URL"""
        request = self.context.get('request')
        if obj.media and request:
            return request.build_absolute_uri(obj.media.url)
        return None
    
    def get_created_display(self, obj):
        """Human-readable date"""
        return obj.created_at.strftime('%d.%m.%Y %H:%M')
















