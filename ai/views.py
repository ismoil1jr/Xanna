# ============================================
# ai/views.py - AI CHAT VIEWS (COMPLETE & FIXED)
# ============================================
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import timedelta

from .models import (
    Category, 
    Conversation, 
    Message, 
    MessageImage,
    DailyMotivation,
    UserStory
)
from .serializers import (
    CategorySerializer,
    ConversationSerializer,
    MessageSerializer,
    SendMessageSerializer,
    UserStorySerializer,
    UserStoryCreateSerializer,
    UserStoryHistorySerializer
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
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    
    def get(self, request):
        categories = Category.objects.filter(is_active=True).order_by('order')
        serializer = CategorySerializer(categories, many=True, context={'request': request})
        
        return Response({
            "success": True,
            "categories": serializer.data
        })


# ============================================
# USER STORY VIEWS
# ============================================

class UserStoryView(APIView):
    """
    KUNLIK STORY (Active)
    
    GET /api/ai/story/
    - Faol story ni olish (24 soat ichida)
    
    POST /api/ai/story/
    - Yangi story yuklash (kuniga 1 ta)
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
        # AI TAVSIYA GENERATSIYA (REAL IMAGE ANALYSIS!)
        # ========================================
        try:
            ai_service = get_ai_service()
            
            # ✅ USER MA'LUMOTLARI (get_user_info ishlatish)
            user_info = get_user_info(user)
            user_name = user_info.get('first_name') or user_info.get('full_name', 'Foydalanuvchi')
            
            # ✅ PROFESSIONAL SYSTEM PROMPT
            system_prompt = """
Sen professional hayot maslahatchisi, stilist va salomatlik bo'yicha maslahatchi san.

VAZIFA:
Foydalanuvchi o'zining bugungi rasmini yukladi. 
Rasmni DIQQAT BILAN tahlil qilib, quyidagi formatda javob ber:

💖 [RASMDA KO'RGAN NARSALAR - Kiyim, rang, uslub, joy, kayfiyat. JUDA ANIQ VA SHAXSIY!]

🌿 [SALOMATLIK/FAOLLIK - Rasmga asoslanib maslahat. Agar energik ko'rinsa - davom etish, agar charchagan bo'lsa - dam olish]

💊 [VITAMIN/OZUQA - Mavsumga va holatga qarab aniq tavsiya. Masalan: "Qish uchun C vitamini" yoki "Bahor uchun ko'proq meva"]

🚶 [KUNLIK HARAKAT - Bugun uchun KONKRET tavsiya. Masalan: "30 daqiqa yurish" yoki "15 daqiqa yoga"]

MUHIM QOIDALAR:
✅ RASMNI REAL TAHLIL QILING! (Kiyim, rang, joy, kayfiyatni aytib bering)
✅ Har bir qator YANGI belgidan boshlaning (💖, 🌿, 💊, 🚶)
✅ Foydalanuvchi ismini ALBATTA ishlatish
✅ JUDA SHAXSIY va SAMIMIY bo'lsin
✅ FAQAT O'ZBEK TILIDA
✅ Har safar UNIQUE va BOSHQACHA javob bering

YOMON MISOL (generic):
💖 Bugun sen ajoyib ko'rinyapsan!
🌿 O'zingga ishon!

YAXSHI MISOL (specific):
💖 Bu rasmda sen qora ko'ylak va jins shim kiygansiz. Ranglar juda yaxshi mos kelibdi va professional ko'rinish yaratgan. Orqa fonda kitobxona ko'rinib turibdi - intellektual muhit!
🌿 Rasmdan ko'rinib turibdiki, siz juda faol va energik odamsiz. Bu holatni saqlab qolish uchun har kuni ertalab 10 daqiqa cho'zish mashqlari qiling.
"""
            
            # ✅ AI DAN JAVOB OLISH (RASM BILAN!)
            print(f"🔵 DEBUG: Opening image for AI analysis...")
            
            with story.image.open('rb') as img_file:
                print(f"🔵 DEBUG: Image file opened: {story.image.name}")
                print(f"🔵 DEBUG: Calling AI with vision model...")
                
                ai_response = ai_service.ask(
                    message=f"Bu {user_name}ning bugungi rasmi. Rasmni DIQQAT BILAN tahlil qil va yuqoridagi formatda ANIQ tavsiya ber. Rasmda NIMANI ko'ryapsan? (kiyim, rang, joy, kayfiyat - BARCHASI MUHIM!)",
                    system_prompt=system_prompt,
                    user_info=user_info,
                    images=[img_file]
                )
                
                print(f"🟢 DEBUG: AI Response received: {ai_response[:100]}...")
            
            # AI javobni saqlash
            story.ai_response = ai_response.strip()
            story.save(update_fields=['ai_response'])
            
            print(f"🟢 DEBUG: Story saved with AI response")
            
        except Exception as e:
            # ✅ XATOLIK BO'LSA - LOG VA FALLBACK
            print(f"🔴 DEBUG: AI Error: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # Fallback javob (lekin yaxshiroq)
            story.ai_response = (
                f"💖 {user_name}, bugun sen ajoyib ko'rinyapsan! Rasmingiz juda yoqimli.\n"
                f"🌿 Bugun faol va energik ko'rinayapsan. Shu holatni saqlab qol!\n"
                f"💊 Qish mavsumi uchun C va D vitaminlarini qabul qiling. Issiq choy ham foydali.\n"
                f"🚶 Bugun 30 daqiqa yurish va 15 daqiqa cho'zish mashqlarini bajaring."
            )
            story.save(update_fields=['ai_response'])
        
        # Response
        serializer = UserStorySerializer(
            story,
            context={'request': request}
        )
        
        return Response({
            'success': True,
            'message': 'Rasm yuklandi va AI tahlil qildi!',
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
# ai/views.py - QuickChatView (TO'G'RILANGAN)
# ============================================

class QuickChatView(APIView):
    """TEZKOR CHAT"""
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    parser_classes = [MultiPartParser, FormParser]
    
    def post(self, request, category_id):
        category = get_object_or_404(Category, id=category_id, is_active=True)
        user = request.user
        user_info = get_user_info(user)
        
        # ========================================
        # SESSION MANAGEMENT (FIXED!)
        # ========================================
        session_id = request.data.get('session_id')
        conversation = None
        
        if session_id:
            # Session ID berilgan - faqat shu conversation
            conversation = Conversation.objects.filter(
                id=session_id,
                user=user,
                category=category,
                is_active=True
            ).first()
        else:
            # Session ID yo'q - oxirgi active conversation topish
            conversation = Conversation.objects.filter(
                user=user,
                category=category,
                is_active=True,
                expires_at__gt=timezone.now()
            ).order_by('-created_at').first()
            
            if conversation:
                print(f"🟢 Existing conversation reused: {conversation.id}")
        
        # ✅ EXPIRATION CHECK (conversation mavjud bo'lsa)
        if conversation and conversation.deactivate_if_expired():
            return Response({
                "success": False,
                "error": "Suhbat muddati tugadi (2 soat)",
                "expired": True
            }, status=410)
        
        # ========================================
        # YANGI SESSION YARATISH
        # ========================================
        if not conversation:
            conversation = Conversation.objects.create(
                user=user,
                category=category,
                title=f"{category.name_uz} - Chat",
                is_active=True
            )
            
            print(f"🆕 New conversation created: {conversation.id}")
            
            # Salomlashish
            ai_service = get_ai_service()
            user_name = user_info.get('first_name') or user_info.get('full_name', 'Foydalanuvchi')
            greeting = ai_service.generate_greeting(user_name, category.name_uz)
            
            Message.objects.create(
                conversation=conversation,
                role='assistant',
                content=greeting
            )
        
        # XABAR VA RASMLAR
        message_text = request.data.get('message', '').strip()
        images = request.FILES.getlist('images')
        
        if not message_text and not images:
            return Response({
                "success": False,
                "error": "Xabar yoki rasm yuborish kerak"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # RASM VALIDATION
        if images:
            for img in images:
                if img.size > 5 * 1024 * 1024:
                    return Response({
                        "success": False,
                        "error": f"Rasm hajmi 5MB dan oshmasligi kerak"
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                allowed = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
                if img.content_type not in allowed:
                    return Response({
                        "success": False,
                        "error": "Faqat JPG, PNG, WEBP formatlar qabul qilinadi"
                    }, status=status.HTTP_400_BAD_REQUEST)
        
        # USER MESSAGE SAQLASH
        user_message = Message.objects.create(
            conversation=conversation,
            role='user',
            content=message_text or "[Rasm yuborildi]"
        )
        
        # Rasmlar
        if images:
            for image_file in images:
                MessageImage.objects.create(
                    message=user_message,
                    image=image_file
                )
        
        # ========================================
        # ✅ HISTORY OLISH (FIXED!)
        # ========================================
        history = list(
            conversation.messages
            .exclude(id=user_message.id)
            .order_by('-created_at')[:10]
        )
        history.reverse()
        
        # AI JAVOB
        ai_service = get_ai_service()
        
        try:
            ai_response = ai_service.ask(
                message=message_text or "Bu rasmda nima bor?",
                system_prompt=category.system_prompt,
                conversation_history=history,  # ← ✅ HISTORY!
                user_info=user_info,
                images=images if images else None
            )
            
            assistant_message = Message.objects.create(
                conversation=conversation,
                role='assistant',
                content=ai_response
            )
            
            # ✅ BARCHA MESSAGES NI OLISH (Frontend display uchun)
            all_messages = conversation.messages.all().order_by('created_at')
            messages_data = []
            
            for msg in all_messages:
                msg_data = {
                    "id": msg.id,
                    "role": msg.role,
                    "content": msg.content,
                    "created_at": msg.created_at.strftime('%H:%M'),
                    "images": []
                }
                
                # Agar message da rasmlar bo'lsa
                if msg.images.exists():
                    msg_data["images"] = [
                        request.build_absolute_uri(img.image.url) 
                        for img in msg.images.all()
                    ]
                
                messages_data.append(msg_data)
            
            # ✅ TIME REMAINING
            time_remaining = conversation.time_remaining_minutes
            
            return Response({
                "success": True,
                "session_id": conversation.id,
                "category": {
                    "id": category.id,
                    "name": category.name_uz
                },
                
                # ✅ EXPIRATION INFO
                "expires_at": conversation.expires_at.isoformat() if conversation.expires_at else None,
                "time_remaining_minutes": time_remaining,
                
                # ✅ BARCHA MESSAGES (Frontend display uchun)
                "messages": messages_data,
                
                # ✅ Backward compatibility (oxirgi 2 ta)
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
            print(f"🔴 DEBUG: Quick Chat AI Error: {str(e)}")
            import traceback
            traceback.print_exc()
            
            return Response({
                "success": False,
                "error": f"AI xatolik: {str(e)}"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ============================================
# CHAT VIEW (Full History)
# ============================================

class ChatView(APIView):
    """
    CHAT - Asosiy chat endpoint (with history)
    
    GET /api/ai/chat/{category_id}/
        - Yangi conversation yaratish
    
    POST /api/ai/chat/{category_id}/
        - Xabar yuborish (history bilan)
    
    DELETE /api/ai/chat/{category_id}/
        - Chatni tugatish
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    
    def get(self, request, category_id):
        """Yangi conversation yaratish"""
        category = get_object_or_404(Category, id=category_id, is_active=True)
        user = request.user
        user_info = get_user_info(user)
        user_name = user_info.get('first_name') or user_info.get('full_name', 'Foydalanuvchi')
        
        # Yangi conversation
        conversation = Conversation.objects.create(
            user=user,
            category=category,
            title=f"{category.name_uz} bilan suhbat",
            is_active=True
        )
        
        # Salomlashish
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
        """Xabar yuborish (history bilan)"""
        category = get_object_or_404(Category, id=category_id, is_active=True)
        user = request.user
        user_info = get_user_info(user)
        
        # Conversation ID
        conversation_id = request.data.get('conversation_id')
        
        if not conversation_id:
            return Response({
                "success": False,
                "error": "conversation_id majburiy"
            }, status=status.HTTP_400_BAD_REQUEST)
        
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
        
        # Validation
        serializer = SendMessageSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        
        message_text = serializer.validated_data['message']
        images = request.FILES.getlist('images')
        
        # Rasm validation
        if images:
            for img in images:
                if img.size > 5 * 1024 * 1024:
                    return Response({
                        "success": False,
                        "error": f"Rasm hajmi 5MB dan oshmasligi kerak: {img.name}"
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                allowed = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
                if img.content_type not in allowed:
                    return Response({
                        "success": False,
                        "error": "Faqat JPG, PNG, WEBP formatlar qabul qilinadi"
                    }, status=status.HTTP_400_BAD_REQUEST)
        
        # Title yangilash
        if conversation.messages.filter(role='user').count() == 0 and message_text:
            conversation.title = generate_title(message_text)
            conversation.save(update_fields=['title'])
        
        # User message
        user_message = Message.objects.create(
            conversation=conversation,
            role='user',
            content=message_text or "[Rasm yuborildi]"
        )
        
        # Rasmlar
        if images:
            for image_file in images:
                MessageImage.objects.create(
                    message=user_message,
                    image=image_file
                )
        
        # History (oxirgi 20 ta)
        history = list(
            conversation.messages
            .exclude(id=user_message.id)
            .order_by('-created_at')[:20]
        )
        history.reverse()
        
        # AI javob
        try:
            ai_service = get_ai_service()
            
            # Rasmlarni qayta o'qish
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
            
            assistant_message = Message.objects.create(
                conversation=conversation,
                role='assistant',
                content=ai_response
            )
            
            conversation.save(update_fields=['updated_at'])
            
            return Response({
                "success": True,
                "conversation_id": conversation.id,
                "user_message": MessageSerializer(user_message).data,
                "assistant_message": MessageSerializer(assistant_message).data,
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                "success": False,
                "error": str(e),
                "user_message": MessageSerializer(user_message).data,
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def delete(self, request, category_id):
        """Chatni tugatish"""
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
# MOTIVATION
# ============================================

class RefreshMotivationView(APIView):
    """
    MOTIVATSIYANI YANGILASH
    
    POST /api/ai/refresh-motivation/
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user = request.user
        ai_service = get_ai_service()
        user_info = get_user_info(user)
        user_name = user_info.get('first_name') or user_info.get('full_name', 'Foydalanuvchi')
        
        # System prompt
        system_prompt = """
Sen professional life coach va motivatorsan.

VAZIFA:
2-3 jumladan iborat YANGI motivatsion matn yoz.
Matn iliq, shaxsiy va kuchli bo'lsin.
Foydalanuvchi ismini ishlatish MAJBURIY.
FAQAT O'ZBEK TILIDA!
Emoji ishlatma!

Har safar YANGI va UNIQUE matn ber.
"""
        
        try:
            # AI dan yangi motivatsiya
            new_text = ai_service.ask(
                message=f"{user_name} uchun yangi motivatsion matn yoz",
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
# ai/views.py - DAILY MOTIVATION (FIXED!)
# ============================================

import random
import hashlib
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Motivation
from .permissions import HasActiveSubscription


import random
import hashlib
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Motivation
from .permissions import HasActiveSubscription


class DailyMotivationView(APIView):
    """
    KUNLIK MOTIVATSIYA (SODDA!)
    
    GET /api/ai/daily-motivation/
    
    Returns: 4 ta random motivatsiya
    - Har kuni YANGI 4 ta
    - Lekin bir kun ichida BIR XIL 4 ta
    - {user_name} → User ismiga almashadi
    - Faqat obunali userlar uchun ✅
    """
    permission_classes = [IsAuthenticated, HasActiveSubscription]
    
    def get(self, request):
        user = request.user
        
        # ========================================
        # USER ISMINI OLISH
        # ========================================
        if hasattr(user, 'first_name') and user.first_name:
            user_name = user.first_name
        elif hasattr(user, 'get_full_name'):
            full_name = user.get_full_name()
            user_name = full_name.split()[0] if full_name else "Foydalanuvchi"
        else:
            user_name = "Foydalanuvchi"
        
        # ========================================
        # BUGUNGI SANA (seed uchun)
        # ========================================
        today = timezone.now().date()
        
        # Seed: user_id + today
        # Har kuni YANGI, lekin bir kun ichida BIR XIL
        seed_string = f"{user.id}-{today}"
        seed = int(hashlib.md5(seed_string.encode()).hexdigest(), 16)
        
        # ========================================
        # MOTIVATIONS OLISH (FAQAT ACTIVE)
        # ========================================
        motivations = list(
            Motivation.objects.filter(
                is_active=True
            ).values('id', 'text')
        )
        
        if len(motivations) < 4:
            return Response({
                'success': False,
                'error': 'Bazada motivatsiyalar kam (kamida 4 ta kerak)'
            }, status=500)
        
        # ========================================
        # RANDOM 4 TA (har kuni boshqa)
        # ========================================
        random.seed(seed)
        daily_motivations = random.sample(motivations, min(4, len(motivations)))
        
        # ========================================
        # ✅ {user_name} NI REPLACE QILISH
        # ========================================
        result = []
        for m in daily_motivations:
            text = m['text'].replace('{user_name}', user_name)
            
            result.append({
                'id': m['id'],
                'text': text
            })
        
        return Response({
            'success': True,
            'date': str(today),
            'user_name': user_name,
            'count': len(result),
            'motivations': result
        })
