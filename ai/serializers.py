# ============================================
# ai/serializers.py - CHAT SERIALIZERS
# ============================================
from rest_framework import serializers
from .models import Category, Conversation, Message, MessageImage


class CategorySerializer(serializers.ModelSerializer):
    """
    Kategoriya serializer
    
    GET /api/ai/categories/
    """
    class Meta:
        model = Category
        fields = (
            'id',
            'name',
            'name_uz',
            'description',
            'image',
            'order',
        )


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