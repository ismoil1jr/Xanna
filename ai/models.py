# ============================================
# ai/models.py - PROFESSIONAL AI CHAT MODELS
# ============================================
from django.db import models
from django.conf import settings


class Category(models.Model):
    """
    AI Chat kategoriyalari
    
    Masalan: Psixolog, Shifokor, Huquqshunos, Til o'rgatuvchi
    
    Admin system_prompt orqali AI ga buyruq beradi.
    Bu buyruq 1000% ishlaydi!
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Nomi (inglizcha)",
        help_text="Masalan: psychologist, doctor, lawyer"
    )
    
    name_uz = models.CharField(
        max_length=100,
        verbose_name="Nomi (O'zbekcha)",
        help_text="Masalan: Psixolog, Shifokor, Huquqshunos"
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        verbose_name="Tavsif",
        help_text="Kategoriya haqida qisqacha ma'lumot"
    )
    
    image = models.ImageField(
        upload_to='categories/%Y/%m/',
        blank=True,
        null=True,
        verbose_name="Rasm",
        help_text="Kategoriya rasmi (512x512 tavsiya etiladi)"
    )
    
    system_prompt = models.TextField(
        verbose_name="AI Buyrug'i",
        help_text="⚠️ AI bu buyruqqa 1000%% amal qiladi! Juda aniq va batafsil yozing!",
        default="Siz professional yordamchisiz. Foydalanuvchiga yordam bering."
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name="Faol"
    )
    
    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Tartib",
        help_text="Kichik raqam = yuqorida ko'rinadi"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Yaratilgan"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Yangilangan"
    )

    class Meta:
        ordering = ['order', 'name_uz']
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"

    def __str__(self):
        return self.name_uz


class Conversation(models.Model):
    """
    Chat suhbatlari
    
    Har bir user har bir kategoriyada bitta aktiv conversation ga ega.
    Eski conversationlar tarixda saqlanadi.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conversations',
        verbose_name="Foydalanuvchi"
    )
    
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='conversations',
        verbose_name="Kategoriya"
    )
    
    title = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Sarlavha",
        help_text="Birinchi xabardan avtomatik yaratiladi"
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name="Faol",
        help_text="False = arxivlangan"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Boshlangan"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Oxirgi xabar"
    )

    class Meta:
        ordering = ['-updated_at']
        verbose_name = "Suhbat"
        verbose_name_plural = "Suhbatlar"

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.category.name_uz}"
    
    @property
    def message_count(self):
        """Xabarlar soni"""
        return self.messages.count()
    
    @property
    def last_message(self):
        """Oxirgi xabar"""
        return self.messages.last()


class Message(models.Model):
    """
    Chat xabarlari
    
    role:
    - user: Foydalanuvchi xabari
    - assistant: AI javobi
    """
    ROLE_CHOICES = (
        ('user', 'Foydalanuvchi'),
        ('assistant', 'AI'),
    )

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name="Suhbat"
    )
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        verbose_name="Kim"
    )
    
    content = models.TextField(
        verbose_name="Xabar matni"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Vaqti"
    )

    class Meta:
        ordering = ['created_at']
        verbose_name = "Xabar"
        verbose_name_plural = "Xabarlar"

    def __str__(self):
        role_display = "👤" if self.role == 'user' else "🤖"
        return f"{role_display} {self.content[:50]}"


class MessageImage(models.Model):
    """
    Xabarga biriktirilgan rasmlar
    
    User AI ga rasm yuborishi mumkin.
    AI rasm haqida javob beradi.
    """
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name="Xabar"
    )
    
    image = models.ImageField(
        upload_to='chat_images/%Y/%m/',
        verbose_name="Rasm"
    )
    
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Yuklangan"
    )

    class Meta:
        ordering = ['uploaded_at']
        verbose_name = "Rasm"
        verbose_name_plural = "Rasmlar"

    def __str__(self):
        return f"Rasm #{self.id} - Xabar #{self.message.id}"