# ============================================
# ai/utils.py - TO'LIQ FAYL
# ============================================

def get_ai_service():
    """
    AIService singleton pattern
    Har safar yangi instance yaratmaslik uchun
    """
    from .ai_client import AIService
    
    if not hasattr(get_ai_service, '_instance'):
        get_ai_service._instance = AIService()
    return get_ai_service._instance


def get_user_display_name(user):
    """
    User ismini olish (turli variantlar)
    
    Args:
        user: User object
    
    Returns:
        str: User ismi yoki "Foydalanuvchi"
    """
    # first_name mavjud bo'lsa
    if hasattr(user, 'first_name') and user.first_name:
        return user.first_name
    
    # username mavjud bo'lsa
    if hasattr(user, 'username') and user.username:
        return user.username
    
    # get_full_name metodi bo'lsa
    if hasattr(user, 'get_full_name'):
        try:
            full_name = user.get_full_name()
            if full_name and full_name.strip():
                return full_name.split()[0]  # Faqat birinchi so'z
        except:
            pass
    
    # Agar hech narsa bo'lmasa
    return "Foydalanuvchi"


def generate_conversation_title(first_message):
    """
    Birinchi xabardan conversation title yasash
    
    Args:
        first_message: str - Birinchi xabar
    
    Returns:
        str: Title
    """
    if len(first_message) > 50:
        return first_message[:50] + "..."
    return first_message