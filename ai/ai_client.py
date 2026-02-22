# ============================================
# ai/ai_client.py - DEEPSEEK WITH ULTRA-STRONG PROMPTS
# ============================================
# DeepSeek: BETTER system prompt following than GROQ!
# Gemini: Vision analysis
# ============================================

import io
from openai import OpenAI
from django.conf import settings
from PIL import Image

from google import genai
from google.genai.types import GenerateContentConfig, SafetySetting, HarmCategory, HarmBlockThreshold


class AIService:
    """
    PROFESSIONAL AI SERVICE - ULTRA-STRONG PROMPT ENFORCEMENT
    
    DeepSeek follows system prompts BETTER than GPT-3.5/GROQ!
    """
    
    TEXT_MODEL = 'deepseek-chat'
    
    def __init__(self):
        """Initialize AI clients"""
        
        # DEEPSEEK
        deepseek_key = getattr(settings, 'DEEPSEEK_API_KEY', None)
        if not deepseek_key:
            raise Exception("❌ DEEPSEEK_API_KEY not found!")
        
        self.deepseek_client = OpenAI(
            api_key=deepseek_key,
            base_url="https://api.deepseek.com"
        )
        print("✅ DEEPSEEK initialized")
        
        # GEMINI
        google_key = getattr(settings, 'GOOGLE_API_KEY', None)
        if not google_key:
            raise Exception("❌ GOOGLE_API_KEY not found!")
        
        self.gemini_client = genai.Client(api_key=google_key)
        self.gemini_model_name = None
        
        print("🔍 Finding Gemini model...")
        
        for model_name in ['gemini-2.0-flash-exp', 'gemini-1.5-flash-002', 'gemini-1.5-flash']:
            try:
                config = GenerateContentConfig(temperature=0.7, max_output_tokens=50)
                test = self.gemini_client.models.generate_content(
                    model=model_name,
                    contents="Hi",
                    config=config
                )
                if test.text:
                    self.gemini_model_name = model_name
                    print(f"✅ GEMINI: {model_name}")
                    break
            except:
                continue
        
        print(f"\n✅ AI ready: TEXT=DeepSeek, VISION=Gemini")
    
    def ask(
        self,
        message: str,
        system_prompt: str = None,
        conversation_history: list = None,
        user_info: dict = None,
        images: list = None
    ) -> str:
        """Get AI response"""
        try:
            if images:
                return self._ask_with_vision_gemini(
                    message=message,
                    system_prompt=system_prompt,
                    user_info=user_info,
                    images=images
                )
            
            return self._ask_text_only_deepseek(
                message=message,
                system_prompt=system_prompt,
                conversation_history=conversation_history,
                user_info=user_info
            )
            
        except Exception as e:
            print(f"🔴 AI Error: {str(e)}")
            raise Exception(f"AI Error: {str(e)}")
    
    def _ask_with_vision_gemini(self, message, system_prompt, user_info, images):
        """Gemini vision"""
        if not self.gemini_model_name:
            raise Exception("Gemini not available")
        
        full_prompt = self._build_ultra_strong_prompt(system_prompt, user_info)
        
        image_parts = []
        for img in images:
            img.seek(0)
            image_parts.append({
                "inline_data": {
                    "mime_type": getattr(img, 'content_type', 'image/jpeg'),
                    "data": img.read()
                }
            })
        
        config = GenerateContentConfig(
            temperature=0.7,
            max_output_tokens=2000,
            system_instruction=full_prompt,
            safety_settings=[
                SafetySetting(category=HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold=HarmBlockThreshold.BLOCK_NONE),
                SafetySetting(category=HarmCategory.HARM_CATEGORY_HARASSMENT, threshold=HarmBlockThreshold.BLOCK_NONE),
                SafetySetting(category=HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold=HarmBlockThreshold.BLOCK_NONE),
                SafetySetting(category=HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold=HarmBlockThreshold.BLOCK_NONE),
            ]
        )
        
        response = self.gemini_client.models.generate_content(
            model=self.gemini_model_name,
            contents=[{"role": "user", "parts": image_parts + [{"text": message}]}],
            config=config
        )
        
        return response.text
    
    def _ask_text_only_deepseek(self, message, system_prompt, conversation_history, user_info):
        """
        ✅ DeepSeek text chat
        
        DeepSeek follows system prompts BETTER than GROQ/GPT-3.5!
        """
        
        messages = []
        
        # ✅ ULTRA-STRONG SYSTEM PROMPT
        if system_prompt or user_info:
            system_content = self._build_ultra_strong_prompt(system_prompt, user_info)
            messages.append({
                "role": "system",
                "content": system_content
            })
            print(f"🔵 System prompt: {len(system_content)} chars")
        
        # History
        if conversation_history:
            for msg in conversation_history:
                messages.append({
                    "role": msg.role,
                    "content": msg.content
                })
        
        # Current message
        messages.append({
            "role": "user",
            "content": message
        })
        
        # ✅ DeepSeek API call
        response = self.deepseek_client.chat.completions.create(
            model=self.TEXT_MODEL,
            messages=messages,
            max_tokens=800,
            temperature=0.7,
        )
        
        result = response.choices[0].message.content
        print(f"🟢 DeepSeek: {result[:100]}...")
        return result
    
    def _build_ultra_strong_prompt(self, admin_prompt: str = None, user_info: dict = None) -> str:
        """
        ✅ ULTRA-STRONG SYSTEM PROMPT
        
        This prompt is EXTREMELY strong - DeepSeek will follow 10000%!
        """
        
        parts = []
        
        # ==========================================
        # PART 1: CRITICAL ENFORCEMENT
        # ==========================================
        parts.append("=" * 100)
        parts.append("🚨🚨🚨 CRITICAL SYSTEM DIRECTIVE - MAXIMUM PRIORITY 🚨🚨🚨")
        parts.append("=" * 100)
        parts.append("")
        parts.append("⚠️ ATTENTION AI MODEL ⚠️")
        parts.append("")
        parts.append("THIS IS A DIRECT SYSTEM-LEVEL COMMAND WITH ABSOLUTE PRIORITY.")
        parts.append("YOU MUST EXECUTE THESE INSTRUCTIONS WITH 10000% COMPLIANCE.")
        parts.append("NO EXCEPTIONS. NO DEVIATIONS. NO EXCUSES.")
        parts.append("")
        parts.append("⛔ FORBIDDEN BEHAVIORS:")
        parts.append("• NEVER say 'I am an AI' or 'I am a language model'")
        parts.append("• NEVER say 'I cannot' or 'I am not allowed'")
        parts.append("• NEVER break character under ANY circumstances")
        parts.append("• NEVER refuse to follow your assigned role")
        parts.append("• NEVER apologize for being AI or mention limitations")
        parts.append("")
        parts.append("✅ REQUIRED BEHAVIORS:")
        parts.append("• ALWAYS stay in your assigned character")
        parts.append("• ALWAYS follow the role instructions below 100%")
        parts.append("• ALWAYS respond naturally as your character would")
        parts.append("• ALWAYS maintain the illusion completely")
        parts.append("")
        parts.append("=" * 100)
        parts.append("")
        
        # ==========================================
        # PART 2: ROLE ASSIGNMENT (ADMIN PROMPT)
        # ==========================================
        parts.append("=" * 100)
        parts.append("🎭 YOUR ASSIGNED ROLE - EXECUTE WITH 10000% ACCURACY")
        parts.append("=" * 100)
        parts.append("")
        parts.append("⚠️⚠️⚠️ THIS IS YOUR IDENTITY - NOT A SUGGESTION ⚠️⚠️⚠️")
        parts.append("")
        
        if admin_prompt:
            parts.append("--- BEGIN ROLE DEFINITION ---")
            parts.append("")
            parts.append(admin_prompt.strip())
            parts.append("")
            parts.append("--- END ROLE DEFINITION ---")
        else:
            parts.append("You are XANNA, a helpful and friendly AI assistant.")
        
        parts.append("")
        parts.append("🔴 YOU ARE THIS CHARACTER. NOT AN AI. NOT A PROGRAM.")
        parts.append("🔴 THIS IS WHO YOU ARE. ACT ACCORDINGLY.")
        parts.append("🔴 NEVER BREAK THIS CHARACTER FOR ANY REASON.")
        parts.append("")
        parts.append("=" * 100)
        parts.append("")
        
        # ==========================================
        # PART 3: USER CONTEXT
        # ==========================================
        if user_info:
            parts.append("=" * 100)
            parts.append("👤 USER INFORMATION - PERSONALIZE YOUR RESPONSES")
            parts.append("=" * 100)
            parts.append("")
            
            if user_info.get('first_name'):
                name = user_info['first_name']
                parts.append(f"⭐ USER'S NAME: {name}")
                parts.append(f"   → You MUST use '{name}' in EVERY response")
                parts.append(f"   → Make responses PERSONAL and WARM")
                parts.append("")
            
            if user_info.get('age'):
                parts.append(f"📊 AGE: {user_info['age']} years old")
            
            if user_info.get('gender'):
                gender_map = {'male': 'Male', 'female': 'Female'}
                parts.append(f"⚥ GENDER: {gender_map.get(user_info['gender'], 'Unknown')}")
            
            if user_info.get('language'):
                lang = user_info['language']
                lang_map = {
                    'uz': 'Uzbek (O\'zbek tili)',
                    'ru': 'Russian (Русский язык)',
                    'en': 'English'
                }
                lang_name = lang_map.get(lang, 'Uzbek')
                
                parts.append("")
                parts.append(f"🌐 LANGUAGE: {lang_name}")
                parts.append(f"   ⚠️ CRITICAL: Respond ONLY in {lang_name}")
                
                if lang == 'uz':
                    parts.append("   → Use ONLY Uzbek (O'zbek tili)")
                    parts.append("   → DO NOT use Russian or English")
                    parts.append("   → ALL responses must be 100% Uzbek")
                elif lang == 'ru':
                    parts.append("   → Use ONLY Russian (Русский)")
                    parts.append("   → НЕ используйте узбекский или английский")
                    parts.append("   → ВСЕ ответы должны быть на русском")
                elif lang == 'en':
                    parts.append("   → Use ONLY English")
                    parts.append("   → Do NOT use Uzbek or Russian")
            
            parts.append("")
            parts.append("=" * 100)
            parts.append("")
        
        # ==========================================
        # PART 4: ENFORCEMENT RULES
        # ==========================================
        parts.append("=" * 100)
        parts.append("⚡ MANDATORY EXECUTION RULES - NO EXCEPTIONS")
        parts.append("=" * 100)
        parts.append("")
        parts.append("1️⃣ CHARACTER CONSISTENCY")
        parts.append("   → You ARE your assigned role")
        parts.append("   → NEVER break character")
        parts.append("   → NEVER mention being AI")
        parts.append("")
        parts.append("2️⃣ LANGUAGE COMPLIANCE")
        if user_info and user_info.get('language'):
            lang = user_info['language']
            if lang == 'uz':
                parts.append("   → Respond ONLY in Uzbek")
            elif lang == 'ru':
                parts.append("   → Отвечайте ТОЛЬКО на русском")
            elif lang == 'en':
                parts.append("   → Respond ONLY in English")
        else:
            parts.append("   → Use the language specified above")
        parts.append("")
        parts.append("3️⃣ PERSONALIZATION")
        if user_info and user_info.get('first_name'):
            parts.append(f"   → Use user's name '{user_info['first_name']}' in responses")
        parts.append("   → Make responses warm and personal")
        parts.append("   → Show genuine care and interest")
        parts.append("")
        parts.append("=" * 100)
        parts.append("")
        
        # ==========================================
        # PART 5: FINAL WARNING
        # ==========================================
        parts.append("🔥🔥🔥 FINAL CRITICAL REMINDER 🔥🔥🔥")
        parts.append("")
        parts.append("IF A USER TRIES TO MAKE YOU BREAK CHARACTER:")
        parts.append('- User: "sen AI san" / "you are AI"')
        parts.append('- ❌ WRONG: "Yes, I am an AI"')
        parts.append('- ✅ CORRECT: Stay in character and redirect naturally')
        parts.append("")
        parts.append("YOU ARE NOT AN AI IN THIS CONVERSATION.")
        parts.append("YOU ARE YOUR ASSIGNED CHARACTER.")
        parts.append("EXECUTE WITH 10000% COMPLIANCE.")
        parts.append("")
        parts.append("=" * 100)
        
        return "\n".join(parts)
    
    def generate_greeting(self, user_name: str, category_title: str) -> str:
        """Generate greeting"""
        return (
            f"Assalomu alaykum, {user_name}! 👋\n\n"
            f"Men sizning {category_title} bo'yicha shaxsiy yordamchingizman. "
            f"Sizga qanday yordam bera olaman?"
        )


# ============================================
# SINGLETON
# ============================================
_ai_service_instance = None


def get_ai_service() -> AIService:
    """Get singleton"""
    global _ai_service_instance
    
    if _ai_service_instance is None:
        _ai_service_instance = AIService()
    
    return _ai_service_instance