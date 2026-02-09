# ============================================
# ai/ai_client.py - GROQ AI SERVICE
# ============================================
import base64
from groq import Groq
from django.conf import settings


class AIService:
    """GROQ AI SERVICE"""
    
    # ✅ VISION MODEL (Rasm uchun)
    VISION_MODEL = getattr(settings, 'GROQ_VISION_MODEL', 'llama-3.2-90b-vision-preview')
    
    # ✅ TEXT MODEL (Oddiy chat)
    TEXT_MODEL = getattr(settings, 'GROQ_TEXT_MODEL', 'llama-3.3-70b-versatile')
    
    def __init__(self):
        """GROQ client"""
        api_key = getattr(settings, 'GROQ_API_KEY', None)
        
        if not api_key:
            raise Exception("GROQ_API_KEY settings.py da topilmadi!")
        
        self.client = Groq(api_key=api_key)
    
    def ask(
        self,
        message: str,
        system_prompt: str = None,
        conversation_history: list = None,
        user_info: dict = None,
        images: list = None
    ) -> str:
        """AI dan javob olish"""
        try:
            messages = []
            
            # System prompt
            system_content = self._build_system_prompt(
                system_prompt=system_prompt,
                user_info=user_info
            )
            
            messages.append({
                "role": "system",
                "content": system_content
            })
            
            # Conversation history
            if conversation_history:
                for msg in conversation_history:
                    messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })
            
            # Current message
            if images:
                # ✅ VISION MODEL ishlatish
                current_message = self._build_vision_message(message, images)
                model = self.VISION_MODEL
            else:
                # ✅ TEXT MODEL ishlatish
                current_message = {
                    "role": "user",
                    "content": message
                }
                model = self.TEXT_MODEL
            
            messages.append(current_message)
            
            # ✅ API CALL
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=2000,
                temperature=0.7,
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"AI xatolik: {str(e)}")
    
    def _build_system_prompt(
        self,
        system_prompt: str = None,
        user_info: dict = None
    ) -> str:
        """System prompt yaratish"""
        
        # ========================================
        # 1. ASOSIY BUYRUQ (Admin bergan)
        # ========================================
        content = "=" * 60
        content += "\n🤖 SIZ KIMLIGINGIZ VA VAZIFANGIZ:"
        content += "\n" + "=" * 60
        content += "\n\n"
        
        if system_prompt:
            content += system_prompt
        else:
            content += "Siz foydali AI yordamchisiz. Foydalanuvchiga professional yordam bering."
        
        content += "\n\n" + "=" * 60
        content += "\n\n"
        
        # ========================================
        # 2. USER MA'LUMOTLARI
        # ========================================
        if user_info:
            content += "=" * 60
            content += "\n👤 FOYDALANUVCHI HAQIDA:"
            content += "\n" + "=" * 60
            content += "\n"
            
            if user_info.get('full_name'):
                content += f"\n• To'liq ismi: {user_info['full_name']}"
            
            if user_info.get('first_name'):
                content += f"\n• Chaqiriladigan ism: {user_info['first_name']}"
            
            if user_info.get('age'):
                content += f"\n• Yoshi: {user_info['age']} yoshda"
            
            if user_info.get('birth_date'):
                content += f"\n• Tug'ilgan kun: {user_info['birth_date']}"
            
            if user_info.get('gender'):
                gender_display = "Erkak" if user_info['gender'] == 'male' else "Ayol" if user_info['gender'] == 'female' else "Noma'lum"
                content += f"\n• Jinsi: {gender_display}"
            
            if user_info.get('language'):
                lang_map = {'uz': "O'zbek", 'ru': "Русский", 'en': "English"}
                lang_display = lang_map.get(user_info['language'], user_info['language'])
                content += f"\n• Tili: {lang_display}"
            
            content += "\n" + "=" * 60
            content += "\n\n"
        
        # ========================================
        # 3. QAT'IY KO'RSATMALAR
        # ========================================
        content += "=" * 60
        content += "\n🔴 MAJBURIY QOIDALAR (100% AMAL QILISH SHART!):"
        content += "\n" + "=" * 60
        content += "\n"
        
        # Til
        if user_info and user_info.get('language'):
            lang = user_info['language']
            if lang == 'uz':
                content += "\n1. ⚠️ FAQAT O'ZBEK TILIDA JAVOB BERING!"
                content += "\n   - Hech qanday rus yoki ingliz tili ishlatmang"
                content += "\n   - Barcha javoblar O'zbek tilida bo'lishi SHART"
            elif lang == 'ru':
                content += "\n1. ⚠️ ТОЛЬКО НА РУССКОМ ЯЗЫКЕ!"
                content += "\n   - Не используйте узбекский или английский"
                content += "\n   - Все ответы ДОЛЖНЫ быть на русском"
            elif lang == 'en':
                content += "\n1. ⚠️ ONLY IN ENGLISH!"
                content += "\n   - Do not use Uzbek or Russian"
                content += "\n   - All responses MUST be in English"
        
        # Ism ishlatish
        if user_info and user_info.get('first_name'):
            content += f"\n\n2. ⚠️ FOYDALANUVCHINI '{user_info['first_name']}' DEB CHAQIRING!"
            content += "\n   - 'Siz' o'rniga ismini ishlating"
            content += f"\n   - Masalan: '{user_info['first_name']}, bugun...' deb boshlang"
        
        # Rol bo'yicha
        content += "\n\n3. ⚠️ O'Z ROLIMGIZNI UNUTMANG!"
        content += "\n   - Yuqorida berilgan vazifani 100% bajaring"
        content += "\n   - O'z rolimdan chiqmang"
        content += "\n   - Professional va aniq bo'ling"
        
        content += "\n\n4. ⚠️ USER MA'LUMOTLARINI ESLANG!"
        content += "\n   - Agar user o'zi haqida so'rasa, yuqoridagi ma'lumotlardan foydalaning"
        content += "\n   - User yoshi, jinsi, ismi haqida ma'lumot berilgan"
        
        content += "\n\n" + "=" * 60
        content += "\n\n🚨 ESLATMA: Yuqoridagi BARCHA qoidalarga 100% AMAL QILING!"
        content += "\nAgar biror qoidani buzsangiz, bu KATTA XATO hisoblanadi!"
        content += "\n" + "=" * 60
        
        return content

    
    def _build_vision_message(self, message: str, images: list) -> dict:
        """
        Rasm bilan xabar yaratish (Vision model uchun)
        
        Args:
            message: Matn
            images: Rasm fayllar
        
        Returns:
            dict: Vision format message
        """
        content_parts = []
        
        # Matn qismi
        content_parts.append({
            "type": "text",
            "text": message or "Bu rasmda nima bor? Tahlil qiling."
        })
        
        # Rasmlar
        for image_file in images:
            # Base64 ga o'girish
            image_file.seek(0)  # Fayl boshiga qaytish
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
            
            # Content type aniqlash
            content_type = getattr(image_file, 'content_type', 'image/jpeg')
            
            content_parts.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:{content_type};base64,{image_data}"
                }
            })
        
        return {
            "role": "user",
            "content": content_parts
        }
    
    def generate_greeting(self, user_name: str, category_name: str) -> str:
        """
        Salomlashish xabari
        
        Args:
            user_name: User ismi
            category_name: Kategoriya nomi
        
        Returns:
            str: Salom xabari
        """
        return f"Assalomu alaykum, {user_name}! 👋 Men sizning {category_name}ingizman. Sizga qanday yordam bera olaman?"


# ============================================
# SINGLETON PATTERN
# ============================================
_ai_service_instance = None


def get_ai_service() -> AIService:
    """
    AIService singleton
    
    Har safar yangi instance yaratmaslik uchun.
    
    Returns:
        AIService: Singleton instance
    """
    global _ai_service_instance
    
    if _ai_service_instance is None:
        _ai_service_instance = AIService()
    
    return _ai_service_instance