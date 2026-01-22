# ============================================
# ai/ai_client.py - GROQ AI SERVICE
# ============================================
import base64
from groq import Groq
from django.conf import settings


class AIService:
    """
    GROQ AI bilan ishlash
    
    Imkoniyatlar:
    - Matnli xabar yuborish
    - Rasm bilan xabar yuborish (Vision model)
    - Conversation history bilan ishlash
    
    Models:
    - llama-3.3-70b-versatile: Oddiy chat uchun
    - llama-3.2-90b-vision-preview: Rasm tahlili uchun
    """
    
    # Model nomlari
    TEXT_MODEL = 'llama-3.3-70b-versatile'
    VISION_MODEL = 'llama-3.2-90b-vision-preview'
    
    def __init__(self):
        """GROQ client yaratish"""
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
        """
        AI dan javob olish
        
        Args:
            message: User xabari
            system_prompt: Admin bergan buyruq (category.system_prompt)
            conversation_history: Oldingi xabarlar [Message objects]
            user_info: Foydalanuvchi ma'lumotlari {
                'full_name': str,
                'age': int,
                'birth_date': str,
                'gender': str,
                'language': str
            }
            images: Rasm fayllar ro'yxati [InMemoryUploadedFile]
        
        Returns:
            str: AI javobi
        
        Raises:
            Exception: API xatolik bo'lsa
        """
        try:
            messages = []
            
            # ========================================
            # 1. SYSTEM PROMPT (Admin buyrug'i + User info)
            # ========================================
            system_content = self._build_system_prompt(
                system_prompt=system_prompt,
                user_info=user_info
            )
            
            messages.append({
                "role": "system",
                "content": system_content
            })
            
            # ========================================
            # 2. CONVERSATION HISTORY (Oldingi xabarlar)
            # ========================================
            if conversation_history:
                for msg in conversation_history:
                    messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })
            
            # ========================================
            # 3. CURRENT MESSAGE (Joriy xabar)
            # ========================================
            if images:
                # Rasm bilan xabar
                current_message = self._build_vision_message(message, images)
                model = self.VISION_MODEL
            else:
                # Oddiy matnli xabar
                current_message = {
                    "role": "user",
                    "content": message
                }
                model = self.TEXT_MODEL
            
            messages.append(current_message)
            
            # ========================================
            # 4. API CALL
            # ========================================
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
        """
        System prompt yaratish
        
        Admin buyrug'i + user ma'lumotlari = to'liq prompt
        
        Args:
            system_prompt: Admin bergan buyruq
            user_info: User ma'lumotlari dict
        """
        # Default prompt
        content = system_prompt or "Siz foydali AI yordamchisiz."
        
        # User ma'lumotlarini qo'shish
        if user_info:
            content += "\n\n" + "=" * 40
            content += "\n👤 FOYDALANUVCHI HAQIDA MA'LUMOT:"
            content += "\n" + "=" * 40
            
            if user_info.get('full_name'):
                content += f"\n• Ismi: {user_info['full_name']}"
            
            if user_info.get('age'):
                content += f"\n• Yoshi: {user_info['age']} yoshda"
            
            if user_info.get('birth_date'):
                content += f"\n• Tug'ilgan kuni: {user_info['birth_date']}"
            
            if user_info.get('gender'):
                gender_display = "Erkak" if user_info['gender'] == 'male' else "Ayol"
                content += f"\n• Jinsi: {gender_display}"
            
            if user_info.get('language'):
                lang_map = {'uz': "O'zbek", 'ru': "Русский", 'en': "English"}
                lang_display = lang_map.get(user_info['language'], user_info['language'])
                content += f"\n• Tili: {lang_display}"
            
            content += "\n" + "=" * 40
            content += "\n\n📌 ESLATMA: Agar foydalanuvchi o'zi haqida so'rasa (ismi, yoshi, tug'ilgan kuni, jinsi), yuqoridagi ma'lumotlardan foydalaning."
        
        # Til bo'yicha ko'rsatma
        if user_info and user_info.get('language'):
            lang = user_info['language']
            if lang == 'uz':
                content += "\n\n🌐 TIL: Foydalanuvchi bilan O'ZBEK tilida muloqot qiling."
            elif lang == 'ru':
                content += "\n\n🌐 ЯЗЫК: Общайтесь с пользователем на РУССКОМ языке."
            elif lang == 'en':
                content += "\n\n🌐 LANGUAGE: Communicate with the user in ENGLISH."
        
        # Qat'iy buyruq
        content += "\n\n🔴 MUHIM: Yuqoridagi barcha ko'rsatmalarga 100% amal qiling!"
        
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