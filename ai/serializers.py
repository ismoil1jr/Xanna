# ============================================
# ai/serializers.py - CHAT SERIALIZERS
# ============================================
from rest_framework import serializers
from .models import Category, Conversation, Message, MessageImage, UserStory
from django.utils import timezone
from datetime import timedelta

class CategorySerializer(serializers.ModelSerializer):
    """Category serializer - PROFESSIONAL VERSION"""
    
    chat_url = serializers.SerializerMethodField()
    quick_chat_url = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = [
            'id',
            'title',          # ✅ NEW: Qisqa nom
            'name',           # ✅ FIXED: To'liq nom (o'zbekcha)
            'description',
            'image',
            'order',
            'is_active',
            'chat_url',
            'quick_chat_url',
        ]
    
    def get_image(self, obj):
        """Full image URL"""
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None
    
    def get_chat_url(self, obj):
        """Full chat URL"""
        return f"/api/ai/chat/{obj.id}/"
    
    def get_quick_chat_url(self, obj):
        """Quick chat URL"""
        return f"/api/ai/quick-chat/{obj.id}/"


class MessageImageSerializer(serializers.ModelSerializer):
    """
    Xabar rasmi serializer
    """
    class Meta:
        model = MessageImage
        fields = (
            'id',
            'image',
            'uploaded_at',
        )


class MessageSerializer(serializers.ModelSerializer):
    """
    Xabar serializer
    
    Rasmlar bilan birga qaytaradi
    """
    images = MessageImageSerializer(many=True, read_only=True)
    role_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Message
        fields = (
            'id',
            'role',
            'role_display',
            'content',
            'images',
            'created_at',
        )
    
    def get_role_display(self, obj):
        """Role ni chiroyli ko'rsatish"""
        return "Siz" if obj.role == 'user' else "AI"


class ConversationSerializer(serializers.ModelSerializer):
    """
    To'liq suhbat serializer
    
    GET /api/ai/chat/{category_id}/
    
    Barcha xabarlar bilan qaytaradi
    """
    messages = MessageSerializer(many=True, read_only=True)
    category = CategorySerializer(read_only=True)
    message_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Conversation
        fields = (
            'id',
            'category',
            'title',
            'message_count',
            'is_active',
            'created_at',
            'updated_at',
            'messages',
        )


class ConversationListSerializer(serializers.ModelSerializer):
    """
    Suhbatlar ro'yxati serializer
    
    GET /api/ai/history/
    
    Qisqa ma'lumot - xabarlar yo'q
    """
    category = CategorySerializer(read_only=True)
    message_count = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = (
            'id',
            'category',
            'title',
            'message_count',
            'last_message',
            'is_active',
            'created_at',
            'updated_at',
        )
    
    def get_message_count(self, obj):
        """Xabarlar soni"""
        return obj.messages.count()
    
    def get_last_message(self, obj):
        """Oxirgi xabar (qisqacha)"""
        last = obj.messages.last()
        
        if not last:
            return None
        
        return {
            'role': last.role,
            'content': last.content[:100] + ('...' if len(last.content) > 100 else ''),
            'created_at': last.created_at,
        }


class SendMessageSerializer(serializers.Serializer):
    """
    Xabar yuborish serializer
    
    POST /api/ai/chat/{category_id}/
    """
    message = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="Xabar matni (rasm bo'lsa bo'sh bo'lishi mumkin)"
    )
    
    def validate(self, attrs):
        """Xabar yoki rasm bo'lishi kerak"""
        message = attrs.get('message', '').strip()
        request = self.context.get('request')
        
        # Rasmlar bor-yo'qligini tekshirish
        has_images = False
        if request and request.FILES:
            has_images = bool(request.FILES.getlist('images'))
        
        if not message and not has_images:
            raise serializers.ValidationError({
                'message': 'Xabar yoki rasm yuborish kerak'
            })
        
        attrs['message'] = message
        return attrs
    


# ============================================
# ai/serializers.py - UserStory Serializer
# ============================================
from rest_framework import serializers
from .models import UserStory


class UserStorySerializer(serializers.ModelSerializer):
    """Kunlik Story"""
    
    time_remaining_hours = serializers.SerializerMethodField()
    is_expired = serializers.SerializerMethodField()
    
    class Meta:
        model = UserStory
        fields = (
            'id',
            'image',
            'ai_response',
            'is_active',
            'created_at',
            'expires_at',
            'time_remaining_hours',
            'is_expired'
        )
        read_only_fields = ('ai_response', 'expires_at')
    
    def get_time_remaining_hours(self, obj):
        """Qolgan soatlar"""
        if obj.is_expired():
            return 0
        
        remaining = obj.expires_at - timezone.now()
        hours = remaining.total_seconds() / 3600
        return round(hours, 1)
    
    def get_is_expired(self, obj):
        """Vaqt o'tganmi?"""
        return obj.is_expired()


# ai/serializers.py

class UserStoryCreateSerializer(serializers.ModelSerializer):
    """
    Story yaratish (validation bilan)
    """
    class Meta:
        model = UserStory
        fields = ['image']
    
    def validate_image(self, value):
        """
        RASM VALIDATION:
        1. Faqat rasm (video yo'q!)
        2. Max 5MB
        3. Faqat JPG, PNG, WEBP
        """
        if not value:
            raise serializers.ValidationError(
                "Rasm yuklanishi shart"
            )
        
        # ========================================
        # 1. VIDEO CHECK (REJECT!)
        # ========================================
        # Video MIME types
        video_types = [
            'video/mp4',
            'video/mpeg',
            'video/quicktime',  # .mov
            'video/x-msvideo',  # .avi
            'video/x-matroska', # .mkv
            'video/webm',
            'video/3gpp',
            'video/x-flv',
        ]
        
        if value.content_type in video_types:
            raise serializers.ValidationError(
                "❌ Video yuklash mumkin emas! Faqat rasm (JPG, PNG, WEBP) qabul qilinadi."
            )
        
        # Video extension check (backup)
        video_extensions = ['.mp4', '.mov', '.avi', '.mkv', '.webm', '.3gp', '.flv', '.mpeg']
        if any(value.name.lower().endswith(ext) for ext in video_extensions):
            raise serializers.ValidationError(
                "❌ Video format! Faqat rasm yuklang (JPG, PNG, WEBP)"
            )
        
        # ========================================
        # 2. SIZE CHECK (MAX 5MB)
        # ========================================
        max_size = 5 * 1024 * 1024  # 5MB in bytes
        
        if value.size > max_size:
            size_mb = value.size / (1024 * 1024)
            raise serializers.ValidationError(
                f"❌ Rasm hajmi juda katta: {size_mb:.1f}MB. "
                f"Maksimal: 5MB"
            )
        
        # ========================================
        # 3. FORMAT CHECK (FAQAT RASM!)
        # ========================================
        allowed_types = [
            'image/jpeg',
            'image/jpg',
            'image/png',
            'image/webp',
        ]
        
        if value.content_type not in allowed_types:
            raise serializers.ValidationError(
                f"❌ Noto'g'ri format: {value.content_type}. "
                f"Faqat JPG, PNG, WEBP qabul qilinadi."
            )
        
        # Extension check (backup)
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.webp']
        if not any(value.name.lower().endswith(ext) for ext in allowed_extensions):
            raise serializers.ValidationError(
                "❌ Faqat .jpg, .png, .webp formatlar qabul qilinadi"
            )
        
        return value
    
    def validate(self, attrs):
        """Extra validation"""
        user = self.context['request'].user
        
        # ========================================
        # KUNIGA 1 TA LIMIT
        # ========================================
        # Bugungi active story bormi?
        from django.utils import timezone
        
        active_story = UserStory.objects.filter(
            user=user,
            is_active=True,
            created_at__date=timezone.now().date()
        ).first()
        
        if active_story:
            raise serializers.ValidationError({
                'image': "❌ Bugun allaqachon story yuklangansiz! "
                         "Ertaga qayta yuklashingiz mumkin."
            })
        
        return attrs

class UserStoryHistorySerializer(serializers.ModelSerializer):
    """Story History (barcha rasmlar)"""
    
    days_ago = serializers.SerializerMethodField()
    
    class Meta:
        model = UserStory
        fields = (
            'id',
            'image',
            'ai_response',
            'created_at',
            'days_ago'
        )
    
    def get_days_ago(self, obj):
        """Necha kun oldin?"""
        delta = timezone.now() - obj.created_at
        return delta.days