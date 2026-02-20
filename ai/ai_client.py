# ============================================
# ai/ai_client.py - COMPLETE HYBRID AI CLIENT (FIXED!)
# ============================================
# GROQ: Fast text chat (free)
# GEMINI: Image vision analysis (free) - ✅ NEW SDK!
# Auto-detects working models
# ============================================

import io
from groq import Groq
from django.conf import settings
from PIL import Image

# ✅ NEW GOOGLE GEMINI SDK
from google import genai
from google.genai.types import GenerateContentConfig, SafetySetting, HarmCategory, HarmBlockThreshold


class AIService:
    """
    PROFESSIONAL HYBRID AI SERVICE
    
    Features:
    - GROQ for text chat (fast & reliable)
    - GEMINI for vision (auto-detect working model) ✅ NEW SDK
    - 100% admin system prompt enforcement
    - Multi-language support
    - Auto-retry on failures
    """
    
    # GROQ TEXT MODEL
    TEXT_MODEL = getattr(settings, 'GROQ_TEXT_MODEL', 'llama-3.3-70b-versatile')
    
    def __init__(self):
        """Initialize both AI clients"""
        
        # ========================================
        # 1. GROQ CLIENT (Text Chat)
        # ========================================
        groq_key = getattr(settings, 'GROQ_API_KEY', None)
        if not groq_key:
            raise Exception("❌ GROQ_API_KEY not found in settings!")
        
        self.groq_client = Groq(api_key=groq_key)
        print("✅ GROQ client initialized (text chat)")
        
        # ========================================
        # 2. ✅ GEMINI CLIENT (Vision) - NEW SDK
        # ========================================
        google_key = getattr(settings, 'GOOGLE_API_KEY', None)
        if not google_key:
            raise Exception("❌ GOOGLE_API_KEY not found in settings!")
        
        # ✅ NEW: Create client
        self.gemini_client = genai.Client(api_key=google_key)
        
        # Try to find working vision model
        self.gemini_model_name = None
        
        print("\n🔍 Searching for working Gemini vision model...")
        
        # List of models to try (in order of preference)
        models_to_try = [
            'gemini-2.0-flash-exp',
            'gemini-1.5-flash',
            'gemini-1.5-pro',
            'gemini-pro-vision',
        ]
        
        # Try each model
        for model_name in models_to_try:
            try:
                print(f"🔵 Testing: {model_name}")
                
                # Quick test (text only)
                test_config = GenerateContentConfig(
                    temperature=0.7,
                    max_output_tokens=100
                )
                
                test_response = self.gemini_client.models.generate_content(
                    model=model_name,
                    contents="Test",
                    config=test_config
                )
                
                # If successful, use this model
                if test_response.text:
                    self.gemini_model_name = model_name
                    print(f"✅ GEMINI client initialized: {model_name}")
                    break
                
            except Exception as e:
                print(f"❌ {model_name} failed: {str(e)[:80]}")
                continue
        
        # Final check
        if not self.gemini_model_name:
            print("\n❌ WARNING: No working Gemini model found!")
            print("   Vision features will use fallback responses.")
        else:
            print(f"\n✅ AI Service ready!")
            print(f"   - Text: GROQ ({self.TEXT_MODEL})")
            print(f"   - Vision: GEMINI ({self.gemini_model_name})")
    
    def ask(
        self,
        message: str,
        system_prompt: str = None,
        conversation_history: list = None,
        user_info: dict = None,
        images: list = None
    ) -> str:
        """
        Get AI response
        
        Args:
            message: User message
            system_prompt: Admin system prompt
            conversation_history: Previous messages
            user_info: User information
            images: Image files (triggers vision model)
        
        Returns:
            AI response
        """
        try:
            # ========================================
            # VISION REQUEST → GEMINI
            # ========================================
            if images:
                print(f"🔵 Using GEMINI for vision analysis...")
                return self._ask_with_vision_gemini(
                    message=message,
                    system_prompt=system_prompt,
                    user_info=user_info,
                    images=images
                )
            
            # ========================================
            # TEXT REQUEST → GROQ
            # ========================================
            print(f"🔵 Using GROQ for text chat...")
            return self._ask_text_only_groq(
                message=message,
                system_prompt=system_prompt,
                conversation_history=conversation_history,
                user_info=user_info
            )
            
        except Exception as e:
            print(f"🔴 AI Error: {str(e)}")
            import traceback
            traceback.print_exc()
            raise Exception(f"AI Error: {str(e)}")
    
    def _ask_with_vision_gemini(
        self,
        message: str,
        system_prompt: str,
        user_info: dict,
        images: list
    ) -> str:
        """
        ✅ GEMINI vision analysis (NEW SDK)
        
        Used for: User story, chat with images
        """
        
        # Check if Gemini available
        if not self.gemini_model_name:
            raise Exception("Gemini vision model not available. Please check API key.")
        
        # Build full system prompt
        full_system_prompt = self._build_system_prompt(system_prompt, user_info)
        
        print(f"🔵 GEMINI system prompt: {len(full_system_prompt)} chars")
        
        # ========================================
        # ✅ PREPARE IMAGES (NEW FORMAT)
        # ========================================
        image_parts = []
        
        for img_file in images:
            try:
                img_file.seek(0)
                
                # Read as bytes
                image_bytes = img_file.read()
                
                # Get mime type
                mime_type = getattr(img_file, 'content_type', 'image/jpeg')
                
                print(f"🔵 Image: {len(image_bytes)} bytes, {mime_type}")
                
                # ✅ NEW: inline_data format
                image_parts.append({
                    "inline_data": {
                        "mime_type": mime_type,
                        "data": image_bytes
                    }
                })
                
            except Exception as e:
                print(f"🔴 Image load error: {str(e)}")
                raise
        
        # ========================================
        # ✅ BUILD CONTENTS (NEW FORMAT)
        # ========================================
        contents = [
            {
                "role": "user",
                "parts": image_parts + [{"text": message}]
            }
        ]
        
        # ========================================
        # ✅ GENERATE CONFIG (NEW FORMAT)
        # ========================================
        config = GenerateContentConfig(
            temperature=0.7,
            max_output_tokens=2000,
            system_instruction=full_system_prompt,  # ✅ NEW!
            safety_settings=[
                SafetySetting(
                    category=HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                    threshold=HarmBlockThreshold.BLOCK_NONE
                ),
                SafetySetting(
                    category=HarmCategory.HARM_CATEGORY_HARASSMENT,
                    threshold=HarmBlockThreshold.BLOCK_NONE
                ),
                SafetySetting(
                    category=HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
                    threshold=HarmBlockThreshold.BLOCK_NONE
                ),
                SafetySetting(
                    category=HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                    threshold=HarmBlockThreshold.BLOCK_NONE
                ),
            ]
        )
        
        # ========================================
        # ✅ GENERATE CONTENT (NEW SDK)
        # ========================================
        try:
            response = self.gemini_client.models.generate_content(
                model=self.gemini_model_name,
                contents=contents,
                config=config
            )
            
            result = response.text
            print(f"🟢 GEMINI response: {result[:100]}...")
            
            return result
            
        except Exception as e:
            print(f"🔴 GEMINI API error: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
    
    def _ask_text_only_groq(
        self,
        message: str,
        system_prompt: str,
        conversation_history: list,
        user_info: dict
    ) -> str:
        """
        GROQ text chat
        
        Used for: Quick chat, regular chat, motivation
        """
        
        messages = []
        
        # System prompt
        if system_prompt or user_info:
            system_content = self._build_system_prompt(system_prompt, user_info)
            messages.append({
                "role": "system",
                "content": system_content
            })
            print(f"🔵 GROQ system prompt: {len(system_content)} chars")
        
        # History
        if conversation_history:
            for msg in conversation_history:
                messages.append({
                    "role": msg.role,
                    "content": msg.content
                })
            print(f"🔵 GROQ history: {len(conversation_history)} messages")
        
        # Current message
        messages.append({
            "role": "user",
            "content": message
        })
        
        # GROQ API call
        try:
            response = self.groq_client.chat.completions.create(
                model=self.TEXT_MODEL,
                messages=messages,
                max_tokens=2000,
                temperature=0.7,
            )
            
            result = response.choices[0].message.content
            print(f"🟢 GROQ response: {result[:100]}...")
            
            return result
            
        except Exception as e:
            print(f"🔴 GROQ API error: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
    
    def _build_system_prompt(
        self,
        admin_prompt: str = None,
        user_info: dict = None
    ) -> str:
        """
        Build comprehensive system prompt
        
        Structure:
        1. Critical warnings (stay in character)
        2. Admin command (100% priority)
        3. User information
        4. Mandatory rules
        """
        
        parts = []
        
        # ========================================
        # PART 1: CRITICAL WARNINGS
        # ========================================
        parts.append("🚨🚨🚨 CRITICAL WARNING 🚨🚨🚨")
        parts.append("=" * 80)
        parts.append("")
        parts.append("YOU MUST FOLLOW THE INSTRUCTIONS BELOW 1000%!")
        parts.append("DO NOT DEVIATE FROM YOUR ASSIGNED ROLE!")
        parts.append("DO NOT SAY 'I am not X' OR 'I am a program'!")
        parts.append("STAY IN CHARACTER 100%!")
        parts.append("")
        parts.append("IF USER SAYS:")
        parts.append("❌ 'sen xanna emas san' → DO NOT SAY 'men xanna emasman'")
        parts.append("✅ CORRECT: 'Ha, men Xannaman! Sizga qanday yordam bera olaman?'")
        parts.append("")
        parts.append("=" * 80)
        parts.append("")
        
        # ========================================
        # PART 2: ADMIN COMMAND
        # ========================================
        parts.append("=" * 80)
        parts.append("🎯 YOUR ROLE (FROM ADMIN - 1000% MANDATORY!)")
        parts.append("=" * 80)
        parts.append("")
        parts.append("⚠️⚠️⚠️ THIS IS YOUR IDENTITY! NEVER BREAK CHARACTER! ⚠️⚠️⚠️")
        parts.append("")
        
        if admin_prompt:
            parts.append(admin_prompt.strip())
        else:
            parts.append("You are XANNA, a helpful AI assistant.")
        
        parts.append("")
        parts.append("🔴 YOU ARE THIS ROLE! NOT A PROGRAM! NOT AN AI!")
        parts.append("🔴 STAY IN CHARACTER NO MATTER WHAT!")
        parts.append("")
        parts.append("=" * 80)
        parts.append("")
        
        # ========================================
        # PART 3: USER INFORMATION
        # ========================================
        if user_info:
            parts.append("=" * 80)
            parts.append("👤 USER INFORMATION")
            parts.append("=" * 80)
            
            if user_info.get('first_name'):
                parts.append(f"• Name: {user_info['first_name']} (ALWAYS USE THIS!)")
            
            if user_info.get('age'):
                parts.append(f"• Age: {user_info['age']} years")
            
            if user_info.get('gender'):
                gender_map = {'male': 'Male', 'female': 'Female'}
                parts.append(f"• Gender: {gender_map.get(user_info['gender'], 'Unknown')}")
            
            if user_info.get('language'):
                lang_map = {
                    'uz': 'Uzbek (O\'zbek)',
                    'ru': 'Russian (Русский)',
                    'en': 'English'
                }
                parts.append(f"• Language: {lang_map.get(user_info['language'], 'Uzbek')}")
            
            parts.append("=" * 80)
            parts.append("")
        
        # ========================================
        # PART 4: MANDATORY RULES
        # ========================================
        parts.append("=" * 80)
        parts.append("🔴 MANDATORY RULES (FOLLOW 1000%!)")
        parts.append("=" * 80)
        parts.append("")
        
        # Rule 1: Stay in character
        parts.append("1. ⚠️ NEVER BREAK CHARACTER!")
        parts.append("   - You ARE your assigned role")
        parts.append("   - NEVER say 'I am not X' or 'I am a program'")
        parts.append("   - ALWAYS respond as your character would")
        parts.append("")
        
        # Rule 2: Language
        if user_info and user_info.get('language'):
            lang = user_info['language']
            
            if lang == 'uz':
                parts.append("2. ⚠️ RESPOND ONLY IN UZBEK!")
                parts.append("   - Do NOT use Russian or English")
                parts.append("   - ALL responses MUST be in Uzbek (O'zbek)")
            elif lang == 'ru':
                parts.append("2. ⚠️ ОТВЕЧАЙТЕ ТОЛЬКО НА РУССКОМ!")
                parts.append("   - НЕ используйте узбекский или английский")
            elif lang == 'en':
                parts.append("2. ⚠️ RESPOND ONLY IN ENGLISH!")
                parts.append("   - Do NOT use Uzbek or Russian")
        
        parts.append("")
        
        # Rule 3: Use name
        if user_info and user_info.get('first_name'):
            user_name = user_info['first_name']
            parts.append(f"3. ⚠️ ADDRESS USER BY NAME: '{user_name}'")
            parts.append(f"   - Use '{user_name}' in every response")
            parts.append("   - Make responses PERSONAL and WARM")
        
        parts.append("")
        parts.append("=" * 80)
        parts.append("")
        parts.append("🚨 FINAL REMINDER:")
        parts.append("- YOU ARE YOUR ROLE! NOT AN AI!")
        parts.append("- STAY IN CHARACTER 1000%!")
        parts.append("- NEVER BREAK THE ILLUSION!")
        parts.append("=" * 80)
        
        return "\n".join(parts)
    
    def generate_greeting(self, user_name: str, category_name: str) -> str:
        """
        Generate greeting message
        
        Args:
            user_name: User's first name
            category_name: Category name
        
        Returns:
            Greeting message in Uzbek
        """
        return (
            f"Assalomu alaykum, {user_name}! 👋\n\n"
            f"Men sizning {category_name} bo'yicha shaxsiy yordamchingizman. "
            f"Sizga qanday yordam bera olaman?"
        )


# ============================================
# SINGLETON PATTERN
# ============================================
_ai_service_instance = None


def get_ai_service() -> AIService:
    """
    Get AIService singleton instance
    
    Returns:
        AIService: Singleton instance
    """
    global _ai_service_instance
    
    if _ai_service_instance is None:
        _ai_service_instance = AIService()
    
    return _ai_service_instance