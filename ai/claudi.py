# ============================================
# AI APP STRUCTURE:
# ai/
# ├── __init__.py
# ├── models.py          ✅ Category qo'shildi
# ├── serializers.py     ✅ CategorySerializer
# ├── views.py           ✅ HomePage, CategoryChat
# ├── urls.py
# ├── admin.py           ✅ CategoryAdmin
# ├── permissions.py
# ├── ai_client.py       ✅ OpenAI + System prompts
# └── utils.py
# ============================================


# ============================================
# ai/models.py - KATEGORIYALAR QO'SHILDI
# ============================================
from django.db import models
from django.conf import settings


class Category(models.Model):
    """AI Chat kategoriyalari (Admin yaratadi)"""
    name = models.CharField(max_length=100, unique=True)
    name_uz = models.CharField(max_length=100, verbose_name="Nomi (O'zbek)")
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(max_length=50, blank=True, null=True, help_text="Emoji yoki icon nomi")
    system_prompt = models.TextField(
        help_text="Bu kategoriya uchun AI ning xatti-harakati",
        default="Siz professional yordamchisiz. O'zbek tilida batafsil javob bering."
    )
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0, help_text="Tartiblash uchun")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return f"{self.icon or '📁'} {self.name_uz}"


class ChatConversation(models.Model):
    """Chat suhbatlari - har bir kategoriya uchun alohida"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='chat_conversations'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='conversations',
        null=True,
        blank=True
    )
    title = models.CharField(max_length=255, blank=True, null=True)
    is_active = models.BooleanField(default=True, help_text="Suhbat davom etayaptimi?")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        verbose_name = "Chat Conversation"
        verbose_name_plural = "Chat Conversations"
        # Har bir user uchun har bir kategoriyada faqat BITTA aktiv conversation
        unique_together = [['user', 'category', 'is_active']]

    def __str__(self):
        cat = self.category.name_uz if self.category else "Umumiy"
        return f"{self.user} - {cat} ({self.created_at.strftime('%Y-%m-%d')})"


class ChatMessage(models.Model):
    """Chat xabarlari"""
    ROLE_CHOICES = (
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    )

    conversation = models.ForeignKey(
        ChatConversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = "Chat Message"
        verbose_name_plural = "Chat Messages"

    def __str__(self):
        return f"{self.role}: {self.content[:50]}..."


# ============================================
# ai/ai_client.py - OPENAI + PROMPTS
# ============================================
import openai
from django.conf import settings


class AIService:
    """
    OpenAI API orqali AI bilan ishlash
    """
    def __init__(self):
        # OpenAI API Key
        openai.api_key = getattr(settings, 'OPENAI_API_KEY', None)
        
        if not openai.api_key:
            raise Exception("OPENAI_API_KEY topilmadi! settings.py da qo'shing.")
        
        # Model
        self.default_model = getattr(settings, 'OPENAI_MODEL', 'gpt-3.5-turbo')
    
    def ask(self, message: str, category_prompt=None, conversation_history=None, user_name=None) -> str:
        """
        AI dan javob olish
        
        Args:
            message: User xabari
            category_prompt: Kategoriya uchun system prompt
            conversation_history: Oldingi xabarlar
            user_name: User ismi (salomlashish uchun)
        
        Returns:
            str: AI javobi
        """
        try:
            # Messages ro'yxatini tayyorlaymiz
            messages = []
            
            # System prompt (kategoriyaga qarab)
            system_content = category_prompt or "Siz foydali AI yordamchisiz. O'zbek tilida batafsil javob bering."
            
            if user_name:
                system_content += f"\n\nUser ismi: {user_name}. Salomlashganda ismini ishlating."
            
            messages.append({
                "role": "system",
                "content": system_content
            })
            
            # Oldingi suhbat tarixi (agar bor bo'lsa)
            if conversation_history:
                for msg in conversation_history:
                    messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })
            
            # Joriy xabar
            messages.append({
                "role": "user",
                "content": message
            })
            
            # OpenAI API ga so'rov
            response = openai.ChatCompletion.create(
                model=self.default_model,
                messages=messages,
                max_tokens=1500,
                temperature=0.7,
            )
            
            return response.choices[0].message['content']
            
        except Exception as e:
            print(f"❌ AI Xato: {e}")
            raise Exception(f"AI hozircha javob qaytara olmayapti: {str(e)}")
    
    def generate_greeting(self, user_name, category_name):
        """
        Kategoriyaga kirganida avtomatik salomlashish va motivatsiya
        """
        prompts = {
            'Fitness': f"Salom {user_name}! 💪 Bugun sizni fitness maqsadlaringizga erishishda qo'llab-quvvatlayman. Qanday mashqlar yoki maslahatlar kerak?",
            'Health': f"Assalomu alaykum {user_name}! 🏥 Sizning sog'ligingiz menga muhim. Qanday savol yoki muammo bor?",
            'Motivation': f"Salom {user_name}! ⭐ Har bir yangi kun - yangi imkoniyat! Bugun sizni nima motivatsiya qilishim kerak?",
            'Education': f"Salom {user_name}! 📚 O'rganish - eng yaxshi investitsiya. Qanday mavzu bo'yicha yordam kerak?",
        }
        
        return prompts.get(
            category_name,
            f"Salom {user_name}! 👋 Sizga qanday yordam bera olaman?"
        )


# ============================================
# ai/serializers.py
# ============================================
from rest_framework import serializers
from .models import Category, ChatConversation, ChatMessage


class CategorySerializer(serializers.ModelSerializer):
    """Kategoriya serializer"""
    class Meta:
        model = Category
        fields = (
            'id',
            'name',
            'name_uz',
            'description',
            'icon',
            'order'
        )


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ('id', 'role', 'content', 'created_at')
        read_only_fields = ('id', 'created_at')


class ChatConversationSerializer(serializers.ModelSerializer):
    messages = ChatMessageSerializer(many=True, read_only=True)
    category_info = serializers.SerializerMethodField()

    class Meta:
        model = ChatConversation
        fields = (
            'id',
            'category_info',
            'title',
            'is_active',
            'created_at',
            'updated_at',
            'messages'
        )
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def get_category_info(self, obj):
        if obj.category:
            return {
                'id': obj.category.id,
                'name': obj.category.name_uz,
                'icon': obj.category.icon
            }
        return None


# ============================================
# ai/permissions.py
# ============================================
from rest_framework.permissions import BasePermission
from tariffs.utils import get_active_subscription


class HasActiveSubscription(BasePermission):
    """
    Faqat aktiv obunasi bor userlar AI ishlatishi mumkin
    """
    message = "Sizda aktiv obuna yo'q. Iltimos, tarif sotib oling."

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False

        subscription = get_active_subscription(request.user)
        
        if subscription:
            request.subscription = subscription
            return True
        
        return False


# ============================================
# ai/utils.py
# ============================================
from .ai_client import AIService


def get_ai_service():
    """AIService singleton"""
    if not hasattr(get_ai_service, '_instance'):
        get_ai_service._instance = AIService()
    return get_ai_service._instance


# ============================================
# ai/views.py - YANGI STRUKTURADA
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import Category, ChatConversation, ChatMessage
from .serializers import CategorySerializer, ChatConversationSerializer, ChatMessageSerializer
from .permissions import HasActiveSubscription
from .utils import get_ai_service, get_user_display_name


class HomePageView(APIView):
    """
    Home page - Kategoriyalar ro'yxati va user ma'lumotlari
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    
    def get(self, request):
        # User ma'lumotlari
        user = request.user
        user_name = get_user_display_name(user)
        
        # Subscription info
        subscription = request.subscription
        days_remaining = (subscription.expires_at - timezone.now()).days
        
        # Aktiv kategoriyalar
        categories = Category.objects.filter(is_active=True)
        
        # Kunlik motivatsiya
        ai_service = get_ai_service()
        try:
            daily_motivation = f"Assalomu alaykum, {user_name}! 🌟\n\nBugun ajoyib kun bo'ladi! Sizning kelajagingiz yorqin. Har bir qadam muvaffaqiyatga olib boradi. Keling, bugungi kunni samarali o'tkazaylik!"
        except:
            daily_motivation = f"Salom, {user_name}! Bugun ajoyib kun!"
        
        return Response({
            'user': {
                'name': user_name,
                'email': getattr(user, 'email', ''),
            },
            'subscription': {
                'tariff_name': subscription.tariff.name,
                'expires_at': subscription.expires_at,
                'days_remaining': max(days_remaining, 0)
            },
            'daily_motivation': daily_motivation,
            'categories': CategorySerializer(categories, many=True).data
        })


class CategoryChatView(APIView):
    """
    Kategoriya bo'yicha chat
    GET: Mavjud conversation yoki yangi yaratish + greeting
    POST: Xabar yuborish
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    
    def get(self, request, category_id):
        """Conversationni olish yoki yangi yaratish"""
        category = get_object_or_404(Category, id=category_id, is_active=True)
        user = request.user
        user_name = get_user_display_name(user)
        
        # Mavjud aktiv conversation topish
        conversation = ChatConversation.objects.filter(
            user=user,
            category=category,
            is_active=True
        ).first()
        
        # Agar yo'q bo'lsa, yangi yaratamiz
        if not conversation:
            conversation = ChatConversation.objects.create(
                user=user,
                category=category,
                title=f"{category.name_uz} chat",
                is_active=True
            )
            
            # Avtomatik greeting message
            ai_service = get_ai_service()
            greeting = ai_service.generate_greeting(user_name, category.name)
            
            ChatMessage.objects.create(
                conversation=conversation,
                role='assistant',
                content=greeting
            )
        
        serializer = ChatConversationSerializer(conversation)
        return Response(serializer.data)
    
    def post(self, request, category_id):
        """Kategoriya chatiga xabar yuborish"""
        category = get_object_or_404(Category, id=category_id, is_active=True)
        user = request.user
        user_name = get_user_display_name(user)
        
        message = request.data.get('message')
        if not message:
            return Response({
                'error': 'Message bo\'sh bo\'lmasligi kerak'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Aktiv conversationni topish
        conversation = ChatConversation.objects.filter(
            user=user,
            category=category,
            is_active=True
        ).first()
        
        # Agar yo'q bo'lsa, yangi yaratamiz
        if not conversation:
            conversation = ChatConversation.objects.create(
                user=user,
                category=category,
                title=f"{category.name_uz} chat",
                is_active=True
            )
        
        # User xabarini saqlash
        user_message = ChatMessage.objects.create(
            conversation=conversation,
            role='user',
            content=message
        )
        
        # Oldingi xabarlarni olish (oxirgi 20 ta)
        history = conversation.messages.order_by('-created_at')[:20]
        history = list(reversed(history))[:-1]  # Joriy xabarsiz
        
        try:
            # AI javobini olish
            ai_service = get_ai_service()
            ai_response = ai_service.ask(
                message=message,
                category_prompt=category.system_prompt,
                conversation_history=history,
                user_name=user_name
            )
            
            # AI javobini saqlash
            assistant_message = ChatMessage.objects.create(
                conversation=conversation,
                role='assistant',
                content=ai_response
            )
            
            return Response({
                'success': True,
                'conversation_id': conversation.id,
                'user_message': ChatMessageSerializer(user_message).data,
                'assistant_message': ChatMessageSerializer(assistant_message).data
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'error': f'AI xatolik: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def delete(self, request, category_id):
        """Kategoriya chatini tugatish (yangi chat uchun)"""
        category = get_object_or_404(Category, id=category_id)
        
        # Aktiv conversationni topish va is_active=False qilish
        conversation = ChatConversation.objects.filter(
            user=request.user,
            category=category,
            is_active=True
        ).first()
        
        if conversation:
            conversation.is_active = False
            conversation.save(update_fields=['is_active'])
        
        return Response({
            'success': True,
            'message': 'Chat tugatildi. Yangi chat boshlashingiz mumkin.'
        })


class ConversationHistoryView(APIView):
    """
    Userning barcha conversationlari (tarix)
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    
    def get(self, request):
        conversations = ChatConversation.objects.filter(
            user=request.user
        ).select_related('category')
        
        serializer = ChatConversationSerializer(conversations, many=True)
        
        return Response({
            'conversations': serializer.data,
            'count': conversations.count()
        })


# ============================================
# ai/urls.py
# ============================================
from django.urls import path
from .views import (
    HomePageView,
    CategoryChatView,
    ConversationHistoryView
)

app_name = 'ai'

urlpatterns = [
    # Home page
    path('home/', HomePageView.as_view(), name='home'),
    
    # Kategoriya bo'yicha chat
    path('category/<int:category_id>/', CategoryChatView.as_view(), name='category-chat'),
    
    # Tarix
    path('history/', ConversationHistoryView.as_view(), name='history'),
]


# ============================================
# ai/admin.py
# ============================================
from django.contrib import admin
from .models import Category, ChatConversation, ChatMessage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('icon', 'name_uz', 'name', 'is_active', 'order')
    list_editable = ('is_active', 'order')
    list_filter = ('is_active',)
    search_fields = ('name', 'name_uz')
    ordering = ('order', 'name')
    
    fieldsets = (
        ('Asosiy', {
            'fields': ('name', 'name_uz', 'description', 'icon')
        }),
        ('AI Sozlamalari', {
            'fields': ('system_prompt',)
        }),
        ('Qo\'shimcha', {
            'fields': ('is_active', 'order')
        })
    )


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    fields = ('role', 'content', 'created_at')
    readonly_fields = ('created_at',)
    can_delete = True


@admin.register(ChatConversation)
class ChatConversationAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'category',
        'is_active',
        'message_count',
        'created_at'
    )
    list_filter = ('is_active', 'category', 'created_at')
    search_fields = ('user__email', 'user__phone_number')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [ChatMessageInline]
    
    def message_count(self, obj):
        return obj.messages.count()
    message_count.short_description = 'Messages'


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'conversation', 'role', 'short_content', 'created_at')
    list_filter = ('role', 'created_at')
    readonly_fields = ('created_at',)
    
    def short_content(self, obj):
        return obj.content[:100] + '...' if len(obj.content) > 100 else obj.content


# ============================================
# SETTINGS.PY ga QO'SHISH:
# ============================================
"""
INSTALLED_APPS = [
    'ai',
]

# OpenAI
OPENAI_API_KEY = 'sk-proj-...'
OPENAI_MODEL = 'gpt-3.5-turbo'
"""


# ============================================
# ADMIN PANEL da KATEGORIYA YARATISH:
# ============================================
"""
1. Django Admin: /admin/ai/category/add/
2. Misollar:

Kategoriya 1: Fitness
- Name: Fitness
- Name UZ: Fitness va Sport
- Icon: 💪
- System Prompt: "Siz professional fitness trenersisiz. O'zbek tilida mashq rejasi, ovqatlanish va salomatlik bo'yicha maslahat bering. Har doim motivatsiya qiling va professional yondashing."

Kategoriya 2: Health
- Name: Health
- Name UZ: Sog'liq
- Icon: 🏥
- System Prompt: "Siz tibbiy maslahatchi sifatida ishlayman. O'zbek tilida sog'liq, kasalliklar va davolash bo'yicha umumiy ma'lumot bering. Doim shuni eslatib turing: haqiqiy tashxis uchun shifokor bilan maslahatlashing."

Kategoriya 3: Motivation
- Name: Motivation
- Name UZ: Motivatsiya
- Icon: ⭐
- System Prompt: "Siz motivatsion murabbiy va psixologsiz. O'zbek tilida kunlik motivatsiya, maqsadga erishish, o'z-o'zini rivojlantirish bo'yicha ilhom beruvchi va kuchli maslabatlar bering."

Kategoriya 4: Education
- Name: Education
- Name UZ: Ta'lim
- Icon: 📚
- System Prompt: "Siz o'qituvchi va tushuntiruvchisiz. O'zbek tilida har qanday mavzuni oddiy va tushunarli tarzda tushuntiring. Misollar keltiring va qadam-baqadam o'rgating."
"""


# ============================================
# API TEST QILISH:
# ============================================
"""
1. HOME PAGE:
GET /api/ai/home/
Headers: Authorization: Bearer <token>

Response:
{
    "user": {
        "name": "Akmal",
        "email": "akmal@example.com"
    },
    "subscription": {
        "tariff_name": "Basic",
        "expires_at": "2026-01-15T10:00:00Z",
        "days_remaining": 1
    },
    "daily_motivation": "Assalomu alaykum, Akmal! 🌟...",
    "categories": [
        {
            "id": 1,
            "name": "Fitness",
            "name_uz": "Fitness va Sport",
            "icon": "💪",
            "order": 1
        },
        ...
    ]
}

2. KATEGORIYA CHATNI OCHISH:
GET /api/ai/category/1/
Headers: Authorization: Bearer <token>

Response:
{
    "id": 1,
    "category_info": {
        "id": 1,
        "name": "Fitness va Sport",
        "icon": "💪"
    },
    "messages": [
        {
            "id": 1,
            "role": "assistant",
            "content": "Salom Akmal! 💪 Bugun sizni fitness...",
            "created_at": "2026-01-14T10:00:00Z"
        }
    ]
}

3. XABAR YUBORISH:
POST /api/ai/category/1/
Headers: Authorization: Bearer <token>
Body:
{
    "message": "Men kuniga qancha mashq qilishim kerak?"
}

Response:
{
    "success": true,
    "user_message": {...},
    "assistant_message": {
        "content": "Ajoyib savol! Fitness maqsadingizga qarab..."
    }
}

4. CHATNI TUGATISH (yangi chat uchun):
DELETE /api/ai/category/1/
Headers: Authorization: Bearer <token>
"""