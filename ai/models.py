# ============================================
# ai/models.py - PROFESSIONAL AI CHAT MODELS
# ============================================
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta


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
    

# ============================================
# ai/models.py - DailyMotivation (TO'G'RILANGAN)
# ============================================

class DailyMotivation(models.Model):
    """
    Har kuni/5 soatda yangi motivatsiya
    
    User uchun shaxsiy motivatsion matn.
    AI har 5 soatda yangi matn generatsiya qiladi.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='daily_motivation',
        verbose_name="Foydalanuvchi"
    )
    
    text = models.TextField(
        verbose_name="Motivatsiya matni",
        help_text="AI tomonidan generatsiya qilingan"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Yaratilgan"
    )
    
    expires_at = models.DateTimeField(
        verbose_name="Tugash vaqti",
        help_text="5 soatdan keyin yangilanadi",
        blank=True,  # ← QO'SHILDI
        null=True     # ← QO'SHILDI
    )
    
    class Meta:
        verbose_name = "Kunlik Motivatsiya"
        verbose_name_plural = "Kunlik Motivatsiyalar"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.created_at.strftime('%d.%m.%Y %H:%M')}"
    
    def is_expired(self):
        """
        Motivatsiya eskirganmi?
        
        ✅ TO'G'RILANGAN: None check qo'shildi
        """
        if not self.expires_at:  # ← MUHIM!
            return True
        
        return timezone.now() >= self.expires_at
    
    def save(self, *args, **kwargs):
        """
        Yangi saqlanayotganda expires_at ni set qilish
        
        ✅ TO'G'RILANGAN: None check qo'shildi
        """
        if not self.expires_at:  # ← MUHIM!
            self.expires_at = timezone.now() + timedelta(hours=5)
        
        super().save(*args, **kwargs)





class UserStory(models.Model):
    """
    Kunlik User Story (Rasm + AI Tavsiya)
    
    User har kuni 1 ta rasm yuklaydi.
    AI rasm haqida shaxsiy tavsiya beradi.
    24 soatdan keyin o'chadi.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='stories',
        verbose_name="Foydalanuvchi"
    )
    
    image = models.ImageField(
        upload_to='user_stories/%Y/%m/%d/',
        verbose_name="Rasm",
        help_text="User yuklagan kunlik rasm"
    )
    
    ai_response = models.TextField(
        verbose_name="AI Tavsiyasi",
        help_text="AI tomonidan generatsiya qilingan tavsiya",
        blank=True
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name="Faol",
        help_text="24 soat ichida faol"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Yaratilgan"
    )
    
    expires_at = models.DateTimeField(
        verbose_name="Tugash vaqti",
        help_text="24 soatdan keyin"
    )
    
    class Meta:
        verbose_name = "Kunlik Story"
        verbose_name_plural = "Kunlik Storylar"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['user', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.created_at.strftime('%d.%m.%Y')}"
    
    def is_expired(self):
        """24 soat o'tdimi?"""
        return timezone.now() >= self.expires_at
    
    def save(self, *args, **kwargs):
        """Yangi yaratilganda expires_at ni set qilish"""
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=24)
        super().save(*args, **kwargs)
    
    def deactivate_if_expired(self):
        """Agar vaqt o'tgan bo'lsa deactivate qilish"""
        if self.is_expired() and self.is_active:
            self.is_active = False
            self.save(update_fields=['is_active'])
            return True
        return False
    

    