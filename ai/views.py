# ============================================
# ai/views.py - AI CHAT VIEWS
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import Category, Conversation, Message, MessageImage
from .serializers import (
    CategorySerializer,
    ConversationSerializer,
    ConversationListSerializer,
    MessageSerializer,
    SendMessageSerializer,
)
from .permissions import HasActiveSubscription
from .ai_client import get_ai_service


# ============================================
# HELPER FUNCTIONS
# ============================================

def get_user_name(user) -> str:
    """User ismini olish"""
    if hasattr(user, 'first_name') and user.first_name:
        return user.first_name
    if hasattr(user, 'get_full_name'):
        full_name = user.get_full_name()
        if full_name:
            return full_name.split()[0]
    return "Foydalanuvchi"


def get_user_info(user) -> dict:
    """
    User ma'lumotlarini yig'ish (AI uchun)
    
    Returns:
        dict: {
            'full_name': str,
            'first_name': str,
            'age': int or None,
            'birth_date': str or None,
            'gender': str or None,
            'language': str
        }
    """
    info = {
        'full_name': None,
        'first_name': None,
        'age': None,
        'birth_date': None,
        'gender': None,
        'language': 'uz',
    }
    
    # Ism
    if hasattr(user, 'get_full_name'):
        info['full_name'] = user.get_full_name()
    
    if hasattr(user, 'first_name') and user.first_name:
        info['first_name'] = user.first_name
    
    # Yosh
    if hasattr(user, 'age') and user.age:
        info['age'] = user.age
    
    # Tug'ilgan kun
    if hasattr(user, 'birth_date') and user.birth_date:
        info['birth_date'] = user.birth_date.strftime('%d.%m.%Y')
    
    # Jinsi
    if hasattr(user, 'gender') and user.gender:
        info['gender'] = user.gender
    
    # Til
    if hasattr(user, 'language') and user.language:
        info['language'] = user.language
    
    return info


def generate_title(message: str) -> str:
    """Conversation title yaratish"""
    if len(message) > 50:
        return message[:50] + "..."
    return message or "Yangi suhbat"


# ============================================
# CATEGORY VIEWS
# ============================================

class CategoryListView(APIView):
    """
    KATEGORIYALAR RO'YXATI
    
    GET /api/ai/categories/
    
    Response:
    {
        "success": true,
        "categories": [...]
    }
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    
    def get(self, request):
        categories = Category.objects.filter(is_active=True)
        serializer = CategorySerializer(categories, many=True)
        
        return Response({
            "success": True,
            "categories": serializer.data
        })


# ============================================
# HOME VIEW
# ============================================

class HomeView(APIView):
    """
    BOSH SAHIFA
    
    GET /api/ai/home/
    
    Response:
    {
        "success": true,
        "user": {...},
        "subscription": {...},
        "categories": [...],
        "greeting": "..."
    }
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    
    def get(self, request):
        user = request.user
        user_name = get_user_name(user)
        subscription = request.subscription
        
        # Qolgan kunlar
        days_remaining = (subscription.expires_at - timezone.now()).days
        
        # Kategoriyalar
        categories = Category.objects.filter(is_active=True)
        
        return Response({
            "success": True,
            "user": {
                "id": user.id,
                "name": user_name,
                "full_name": user.get_full_name(),
                "phone_number": user.phone_number,
            },
            "subscription": {
                "tariff_name": subscription.tariff.name,
                "expires_at": subscription.expires_at,
                "days_remaining": max(days_remaining, 0),
            },
            "categories": CategorySerializer(categories, many=True).data,
            "greeting": f"Assalomu alaykum, {user_name}! 👋",
        })


# ============================================
# CHAT VIEWS
# ============================================

class ChatView(APIView):
    """
    CHAT - Asosiy chat endpoint
    
    GET /api/ai/chat/{category_id}/
        - Mavjud yoki yangi conversation olish
    
    POST /api/ai/chat/{category_id}/
        - Xabar yuborish (rasm bilan ham mumkin)
    
    DELETE /api/ai/chat/{category_id}/
        - Chatni tugatish (arxivlash)
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    
    def get(self, request, category_id):
        """
        Conversation olish
        
        ⚠️ MUHIM: Har safar YANGI conversation yaratiladi!
        Eski chatlar faqat admin panelda ko'rinadi.
        """
        category = get_object_or_404(Category, id=category_id, is_active=True)
        user = request.user
        user_info = get_user_info(user)
        user_name = user_info.get('first_name') or user_info.get('full_name', 'Foydalanuvchi')
        
        # ✅ Har safar YANGI conversation yaratish
        conversation = Conversation.objects.create(
            user=user,
            category=category,
            title=f"{category.name_uz} bilan suhbat",
            is_active=True
        )
        
        # Salomlashish xabari
        ai_service = get_ai_service()
        greeting = ai_service.generate_greeting(user_name, category.name_uz)
        
        Message.objects.create(
            conversation=conversation,
            role='assistant',
            content=greeting
        )
        
        serializer = ConversationSerializer(conversation)
        
        return Response({
            "success": True,
            "conversation": serializer.data
        })
    
    def post(self, request, category_id):
        """
        Xabar yuborish
        
        Body (form-data):
            conversation_id: int (majburiy)
            message: str (ixtiyoriy agar rasm bo'lsa)
            images: file[] (ixtiyoriy)
        
        Response:
        {
            "success": true,
            "user_message": {...},
            "assistant_message": {...}
        }
        """
        category = get_object_or_404(Category, id=category_id, is_active=True)
        user = request.user
        user_info = get_user_info(user)
        
        # ========================================
        # 1. CONVERSATION ID TEKSHIRISH
        # ========================================
        conversation_id = request.data.get('conversation_id')
        
        if not conversation_id:
            return Response({
                "success": False,
                "error": "conversation_id majburiy"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Conversation mavjudligini tekshirish
        conversation = Conversation.objects.filter(
            id=conversation_id,
            user=user,
            category=category
        ).first()
        
        if not conversation:
            return Response({
                "success": False,
                "error": "Conversation topilmadi"
            }, status=status.HTTP_404_NOT_FOUND)
        
        # ========================================
        # 2. VALIDATION
        # ========================================
        serializer = SendMessageSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        
        message_text = serializer.validated_data['message']
        images = request.FILES.getlist('images')
        
        # ========================================
        # 3. RASM VALIDATION
        # ========================================
        if images:
            for img in images:
                # Hajm tekshirish (max 5MB)
                if img.size > 5 * 1024 * 1024:
                    return Response({
                        "success": False,
                        "error": f"Rasm hajmi 5MB dan oshmasligi kerak: {img.name}"
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                # Format tekshirish
                allowed = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
                if img.content_type not in allowed:
                    return Response({
                        "success": False,
                        "error": "Faqat JPG, PNG, WEBP formatlar qabul qilinadi"
                    }, status=status.HTTP_400_BAD_REQUEST)
        
        # ========================================
        # 4. TITLE YANGILASH (birinchi xabar)
        # ========================================
        if conversation.messages.filter(role='user').count() == 0 and message_text:
            conversation.title = generate_title(message_text)
            conversation.save(update_fields=['title'])
        
        # ========================================
        # 5. USER MESSAGE SAQLASH
        # ========================================
        user_message = Message.objects.create(
            conversation=conversation,
            role='user',
            content=message_text or "[Rasm yuborildi]"
        )
        
        # Rasmlarni saqlash
        if images:
            for image_file in images:
                MessageImage.objects.create(
                    message=user_message,
                    image=image_file
                )
        
        # ========================================
        # 6. AI JAVOB OLISH
        # ========================================
        # Oldingi xabarlar (oxirgi 20 ta)
        history = list(
            conversation.messages
            .exclude(id=user_message.id)
            .order_by('-created_at')[:20]
        )
        history.reverse()
        
        try:
            ai_service = get_ai_service()
            
            # Rasmlarni qayta o'qish uchun seek(0)
            if images:
                for img in images:
                    img.seek(0)
            
            ai_response = ai_service.ask(
                message=message_text or "Bu rasmda nima bor? Tahlil qiling.",
                system_prompt=category.system_prompt,
                conversation_history=history,
                user_info=user_info,
                images=images if images else None
            )
            
            # AI xabarini saqlash
            assistant_message = Message.objects.create(
                conversation=conversation,
                role='assistant',
                content=ai_response
            )
            
            # Conversation yangilash
            conversation.save(update_fields=['updated_at'])
            
            return Response({
                "success": True,
                "conversation_id": conversation.id,
                "user_message": MessageSerializer(user_message).data,
                "assistant_message": MessageSerializer(assistant_message).data,
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            # Xatolik bo'lsa ham user xabari saqlanadi
            return Response({
                "success": False,
                "error": str(e),
                "user_message": MessageSerializer(user_message).data,
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def delete(self, request, category_id):
        """
        Chatni tugatish (arxivlash)
        
        Conversation o'chirilmaydi, faqat is_active=False bo'ladi.
        Yangi GET so'rovda yangi conversation yaratiladi.
        """
        category = get_object_or_404(Category, id=category_id)
        
        conversation = Conversation.objects.filter(
            user=request.user,
            category=category,
            is_active=True
        ).first()
        
        if conversation:
            conversation.is_active = False
            conversation.save(update_fields=['is_active'])
        
        return Response({
            "success": True,
            "message": "Chat tugatildi va arxivlandi"
        })


# ============================================
# HISTORY - FAQAT ADMIN UCHUN
# ============================================
# ⚠️ User uchun history yo'q!
# Barcha chatlar faqat admin panelda ko'rinadi.