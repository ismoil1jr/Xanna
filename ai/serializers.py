# ============================================
# ai/serializers.py - CHAT SERIALIZERS
# ============================================
from rest_framework import serializers
from .models import Category, Conversation, Message, MessageImage, UserStory
from django.utils import timezone
from datetime import timedelta

class CategorySerializer(serializers.ModelSerializer):
    """Category serializer with chat URL"""
    
    chat_url = serializers.SerializerMethodField()
    quick_chat_url = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = [
            'id',
            'name',
            'name_uz',
            'description',
            'image',
            'order',
            'is_active',
            'chat_url',        # ← YANGI!
            'quick_chat_url',  # ← YANGI!
        ]
    
    def get_image(self, obj):
        """Full image URL"""
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None
    
    def get_chat_url(self, obj):
        """Full chat URL (with history)"""
        return f"/api/ai/chat/{obj.id}/"
    
    def get_quick_chat_url(self, obj):
        """Quick chat URL (no history)"""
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


class UserStoryCreateSerializer(serializers.ModelSerializer):
    """Story yaratish"""
    
    class Meta:
        model = UserStory
        fields = ('image',)
    
    def validate_image(self, value):
        """Rasm validatsiya"""
        # Hajm (max 10MB)
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError(
                "Rasm hajmi 10MB dan oshmasligi kerak"
            )
        
        # Format
        allowed_types = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
        if value.content_type not in allowed_types:
            raise serializers.ValidationError(
                "Faqat JPG, PNG, WEBP formatlar qabul qilinadi"
            )
        
        return value
    
    def validate(self, attrs):
        """Kunlik limit tekshirish"""
        user = self.context['request'].user
        
        # Bugun allaqachon yuklangan story bormi?
        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        existing_story = UserStory.objects.filter(
            user=user,
            created_at__gte=today_start
        ).first()
        
        if existing_story:
            raise serializers.ValidationError(
                "Siz bugun allaqachon rasm yuklagansiz. "
                "Yana rasm yuklash uchun ertaga kuting."
            )
        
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