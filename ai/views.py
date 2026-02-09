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

from .models import DailyMotivation
from datetime import timedelta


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
# ai/views.py - UserStory Views
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from django.utils import timezone

from .models import UserStory
from .serializers import (
    UserStorySerializer,
    UserStoryCreateSerializer,
    UserStoryHistorySerializer
)
from .permissions import HasActiveSubscription
from .ai_client import get_ai_service


class UserStoryView(APIView):
    """
    KUNLIK STORY (Active)
    
    GET /api/ai/story/
    - Faol story ni olish (24 soat ichida)
    
    POST /api/ai/story/
    - Yangi story yuklash (kuniga 1 ta)
    
    DELETE /api/ai/story/
    - Storyni o'chirish (manual)
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    parser_classes = [MultiPartParser, FormParser]
    
    def get(self, request):
        """Faol storyni olish"""
        user = request.user
        
        # Faol story topish
        active_story = UserStory.objects.filter(
            user=user,
            is_active=True
        ).first()
        
        if not active_story:
            return Response({
                'success': True,
                'has_story': False,
                'story': None,
                'message': 'Bugun hali rasm yuklamagansiz'
            })
        
        # Vaqt o'tgan bo'lsa deactivate
        if active_story.deactivate_if_expired():
            return Response({
                'success': True,
                'has_story': False,
                'story': None,
                'message': '24 soat o\'tdi. Yangi rasm yuklang!'
            })
        
        serializer = UserStorySerializer(
            active_story,
            context={'request': request}
        )
        
        return Response({
            'success': True,
            'has_story': True,
            'story': serializer.data
        })
    
    def post(self, request):
        """Yangi story yuklash"""
        user = request.user
        
        # Validation
        serializer = UserStoryCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        
        # Story yaratish
        story = serializer.save(user=user)
        
        # ========================================
        # AI TAVSIYA GENERATSIYA
        # ========================================
        try:
            ai_service = get_ai_service()
            
            # User ma'lumotlari
            user_name = user.first_name or user.get_full_name()
            user_gender = "ayol" if user.gender == "female" else "erkak" if user.gender else "inson"
            
            # System prompt
            system_prompt = f"""
Sen professional hayot maslahatchisi va shaxsiy stilistsan.

FOYDALANUVCHI: {user_name} ({user_gender})

VAZIFA:
User rasmi yukladi. Rasmni tahlil qilib, quyidagilarni ber:
1. 💖 Bugungi ko'rinish haqida iliq fikr
2. 🌿 Salomatlik/faollik maslahati
3. 💊 Vitamin/ozuqa tavsiyasi (agar kerak bo'lsa)
4. 🚶 Kunlik faoliyat tavsiyasi

SHART:
- 4 qatordan iborat bo'lsin
- Har bir qator yangi belgidan boshlansin (💖, 🌿, 💊, 🚶)
- JUDA SHAXSIY va SAMIMIY
- O'ZBEK tilida
- User ismini ishlatish
- Ijobiy va ilhomlantiruvchi

NAMUNA FORMAT:
💖 Bugun sen juda nafis ko'rinyapsan.
🌿 Ranglar senga yarashibdi, biroz ochroq kiyim seni yanada ishonchli ko'rsatadi.
💊 Bugun D vitamini ichishni unutmang.
🚶 Kechqurun 15 daqiqa sayr qilfiyatingni ko'taradi.
            """
            
            # AI dan javob olish (rasm bilan)
            with story.image.open('rb') as img_file:
                ai_response = ai_service.ask(
                    message="Bu rasmni tahlil qilib, menga tavsiya ber",
                    system_prompt=system_prompt,
                    images=[img_file]
                )
            
            # AI javobni saqlash
            story.ai_response = ai_response.strip()
            story.save(update_fields=['ai_response'])
            
        except Exception as e:
            # AI xatolik bo'lsa default javob
            story.ai_response = (
                f"💖 {user_name}, bugun sen ajoyib ko'rinyapsan!\n"
                f"🌿 Har doim o'zingga ishoning va baxtli bo'ling.\n"
                f"💊 Sog'lom ovqatlanishni unutmang.\n"
                f"🚶 Bugun 30 daqiqa yuring va hordiq chiqaring."
            )
            story.save(update_fields=['ai_response'])
        
        # Response
        serializer = UserStorySerializer(
            story,
            context={'request': request}
        )
        
        return Response({
            'success': True,
            'message': 'Rasm yuklandi va AI tavsiya berdi!',
            'story': serializer.data
        }, status=status.HTTP_201_CREATED)
    



class UserStoryHistoryView(APIView):
    """
    STORY HISTORY
    
    GET /api/ai/story/history/
    - Barcha yuklangan rasmlarni ko'rish
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    
    def get(self, request):
        """History olish"""
        user = request.user
        
        # Barcha storylar (faol + faol emas)
        stories = UserStory.objects.filter(
            user=user
        ).order_by('-created_at')
        
        serializer = UserStoryHistorySerializer(
            stories,
            many=True,
            context={'request': request}
        )
        
        return Response({
            'success': True,
            'total': stories.count(),
            'stories': serializer.data
        })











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



class RefreshMotivationView(APIView):
    """
    MOTIVATSIYANI YANGILASH
    
    POST /api/ai/refresh-motivation/
    
    User majburiy yangilash tugmasini bosganida
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user = request.user
        ai_service = get_ai_service()
        user_name = user.first_name or user.get_full_name()
        
        # User info
        user_info = {
            'full_name': user.get_full_name(),
            'first_name': user_name,
            'age': user.age if hasattr(user, 'age') else None,
            'gender': user.gender,
        }
        
        # AI prompt
        system_prompt = f"""
Sen professional life coach va motivatorsan.

FOYDALANUVCHI:
- Ismi: {user_name}
- Jinsi: {"Ayol" if user.gender == "female" else "Erkak" if user.gender else "Noma'lum"}

VAZIFA:
2-3 jumladan iborat YANGI motivatsion matn yoz.
Matn iliq, shaxsiy va kuchli bo'lsin.
O'ZBEK tilida!
Emoji ishlatma!
"""
        
        try:
            # AI dan yangi motivatsiya
            new_text = ai_service.ask(
                message="Yangi motivatsion matn yoz",
                system_prompt=system_prompt,
                user_info=user_info
            )
            
            # Motivatsiyani yangilash yoki yaratish
            motivation, created = DailyMotivation.objects.get_or_create(
                user=user,
                defaults={
                    'text': new_text.strip(),
                    'expires_at': timezone.now() + timedelta(hours=5)
                }
            )
            
            if not created:
                motivation.text = new_text.strip()
                motivation.expires_at = timezone.now() + timedelta(hours=5)
                motivation.save()
            
            return Response({
                "success": True,
                "motivation": {
                    "text": motivation.text,
                    "created_at": motivation.created_at.strftime('%d.%m.%Y %H:%M'),
                    "expires_at": motivation.expires_at.strftime('%d.%m.%Y %H:%M'),
                    "expires_in_hours": round((motivation.expires_at - timezone.now()).total_seconds() / 3600, 1)
                }
            })
            
        except Exception as e:
            return Response({
                "success": False,
                "error": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ============================================
# ai/views.py - QUICK CHAT (History yo'q)
# ============================================

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from django.shortcuts import get_object_or_404

from .models import Category, Conversation, Message
from .permissions import HasActiveSubscription
from .ai_client import get_ai_service


class QuickChatView(APIView):
    """
    TEZKOR CHAT - Kategoriya uchun
    
    POST /api/ai/quick-chat/{category_id}/
    
    MUHIM:
    - Har safar yangi conversation
    - History SAQLANMAYDI
    - Obuna kerak
    
    Body:
        session_id: int (ixtiyoriy, frontend saqlaydi)
        message: str
        images: file[] (ixtiyoriy)
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    parser_classes = [MultiPartParser, FormParser]
    
    def post(self, request, category_id):
        category = get_object_or_404(Category, id=category_id, is_active=True)
        user = request.user
        
        # ========================================
        # 1. SESSION ID (Frontend yuboradi)
        # ========================================
        session_id = request.data.get('session_id')
        
        if session_id:
            # Mavjud sessiyani topish
            conversation = Conversation.objects.filter(
                id=session_id,
                user=user,
                category=category,
                is_active=True
            ).first()
        else:
            conversation = None
        
        # Agar sessiya yo'q → yangi yaratish
        if not conversation:
            conversation = Conversation.objects.create(
                user=user,
                category=category,
                title=f"{category.name_uz} - Chat",
                is_active=True
            )
            
            # Salomlashish xabari
            ai_service = get_ai_service()
            user_name = user.first_name or user.get_full_name()
            
            greeting = f"Assalomu alaykum, {user_name}! 👋 Men XANNA - sizning {category.name_uz} bo'yicha yordamchingizman. Sizga qanday yordam bera olaman?"
            
            Message.objects.create(
                conversation=conversation,
                role='assistant',
                content=greeting
            )
        
        # ========================================
        # 2. XABAR VA RASMLAR
        # ========================================
        message_text = request.data.get('message', '').strip()
        images = request.FILES.getlist('images')
        
        if not message_text and not images:
            return Response({
                "success": False,
                "error": "Xabar yoki rasm yuborish kerak"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # ========================================
        # 3. USER XABARINI SAQLASH
        # ========================================
        user_message = Message.objects.create(
            conversation=conversation,
            role='user',
            content=message_text or "[Rasm yuborildi]"
        )
        
        # ========================================
        # 4. AI JAVOB (History yo'q!)
        # ========================================
        ai_service = get_ai_service()
        
        try:
            ai_response = ai_service.ask(
                message=message_text or "Bu rasmda nima bor?",
                system_prompt=category.system_prompt,
                conversation_history=[],  # ← HISTORY YO'Q!
                user_info={
                    'first_name': user.first_name or user.get_full_name(),
                    'age': user.age if hasattr(user, 'age') else None,
                    'gender': user.gender
                },
                images=images if images else None
            )
            
            assistant_message = Message.objects.create(
                conversation=conversation,
                role='assistant',
                content=ai_response
            )
            
            return Response({
                "success": True,
                "session_id": conversation.id,
                "category": {
                    "id": category.id,
                    "name": category.name_uz
                },
                "user_message": {
                    "id": user_message.id,
                    "content": user_message.content,
                    "created_at": user_message.created_at.strftime('%H:%M')
                },
                "assistant_message": {
                    "id": assistant_message.id,
                    "content": assistant_message.content,
                    "created_at": assistant_message.created_at.strftime('%H:%M')
                }
            })
            
        except Exception as e:
            return Response({
                "success": False,
                "error": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def delete(self, request, category_id):
        """
        Chatni tugatish
        
        DELETE /api/ai/quick-chat/{category_id}/
        
        Body:
            session_id: int
        """
        session_id = request.data.get('session_id')
        
        if not session_id:
            return Response({
                "success": False,
                "error": "session_id kerak"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        conversation = Conversation.objects.filter(
            id=session_id,
            user=request.user
        ).first()
        
        if conversation:
            conversation.is_active = False
            conversation.save()
        
        return Response({
            "success": True,
            "message": "Chat tugatildi"
        })