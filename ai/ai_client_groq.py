from groq import Groq
from django.conf import settings

class AIService:
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.default_model = "llama-3.3-70b-versatile"
    
    def ask(self, message, category_prompt=None, conversation_history=None, user_name=None):
        messages = []
        
        system_content = category_prompt or "Siz foydali AI yordamchisiz."
        if user_name:
            system_content += f"\n\nFoydalanuvchi: {user_name}"
        system_content += "\n\n🔴 Yuqoridagi buyruqlarga 100% amal qiling!"
        
        messages.append({"role": "system", "content": system_content})
        
        if conversation_history:
            for msg in conversation_history:
                messages.append({"role": msg.role, "content": msg.content})
        
        messages.append({"role": "user", "content": message})
        
        response = self.client.chat.completions.create(
            model=self.default_model,
            messages=messages,
            max_tokens=1500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    def generate_greeting(self, user_name, category_name):
        return f"Salom {user_name}! 👋"
    