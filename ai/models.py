# ============================================
# ai/models.py - COMPLETE AI MODELS
# ============================================
# Features:
# - Chat 2 soat auto-expire
# - Story admin panel visibility
# - User daily limits
# - Professional structure
# ============================================

from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta


class Category(models.Model):
    """
    AI Chat kategoriyalari
    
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
    
    ✅ YANGI: 2 soat auto-expire
    
    Har bir conversation 2 soat faol.
    2 soatdan keyin avtomatik deactivate bo'ladi.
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
        help_text="False = arxivlangan yoki muddati o'tgan"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Boshlangan"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Oxirgi xabar"
    )
    
    # ✅ YANGI: Expiration
    expires_at = models.DateTimeField(
        verbose_name="Tugash vaqti",
        help_text="2 soatdan keyin",
        blank=True,
        null=True
    )

    class Meta:
        ordering = ['-updated_at']
        verbose_name = "Suhbat"
        verbose_name_plural = "Suhbatlar"
        indexes = [
            models.Index(fields=['user', '-updated_at']),
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['expires_at']),
        ]

    def __str__(self):
        status = "🟢 Faol" if self.is_active else "⚪ Arxiv"
        return f"{status} - {self.user.get_full_name()} - {self.category.name_uz}"
    
    def save(self, *args, **kwargs):
        """Yangi conversation yaratilganda 2 soat qo'shish"""
        if not self.pk and not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=2)
        super().save(*args, **kwargs)
    
    def is_expired(self):
        """2 soat o'tdimi?"""
        if not self.expires_at:
            return False
        return timezone.now() >= self.expires_at
    
    def deactivate_if_expired(self):
        """Agar vaqt o'tgan bo'lsa deactivate qilish"""
        if self.is_expired() and self.is_active:
            self.is_active = False
            self.save(update_fields=['is_active'])
            return True
        return False
    
    @property
    def time_remaining_minutes(self):
        """Qolgan daqiqalar"""
        if not self.expires_at or self.is_expired():
            return 0
        
        remaining = self.expires_at - timezone.now()
        return int(remaining.total_seconds() / 60)
    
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
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
        ]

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


class DailyMotivation(models.Model):
    """
    Har 5 soatda yangi motivatsiya
    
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
        blank=True,
        null=True
    )
    
    class Meta:
        verbose_name = "Kunlik Motivatsiya"
        verbose_name_plural = "Kunlik Motivatsiyalar"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.created_at.strftime('%d.%m.%Y %H:%M')}"
    
    def is_expired(self):
        """Motivatsiya eskirganmi?"""
        if not self.expires_at:
            return True
        return timezone.now() >= self.expires_at
    
    def save(self, *args, **kwargs):
        """Yangi saqlanayotganda expires_at ni set qilish"""
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=5)
        super().save(*args, **kwargs)




# ============================================
# ai/models.py - ADD MOTIVATION MODEL
# ============================================
# Add this to your existing ai/models.py file

class Motivation(models.Model):
    """
    STATIC MOTIVATSION GAPLAR
    
    500 ta gap - har kuni random 4 ta
    Ayol/Erkak uchun har xil
    """
    text = models.TextField(
        verbose_name="Motivatsiya matni",
        help_text="Qisqa, iliq, kuchli gap (2-3 jumla)"
    )
    
    gender = models.CharField(
        max_length=10,
        choices=[
            ('female', 'Ayol'),
            ('male', 'Erkak'),
            ('all', 'Hammaga'),
        ],
        default='female',
        verbose_name="Kim uchun"
    )
    
    category = models.CharField(
        max_length=50,
        choices=[
            ('success', 'Muvaffaqiyat'),
            ('beauty', 'Go\'zallik'),
            ('health', 'Salomatlik'),
            ('happiness', 'Baxt'),
            ('strength', 'Kuch'),
            ('inspiration', 'Ilhom'),
            ('love', 'Muhabbat'),
            ('confidence', 'Ishonch'),
        ],
        default='inspiration',
        verbose_name="Kategoriya"
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name="Faol"
    )
    
    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Tartib"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Yaratilgan"
    )
    
    class Meta:
        verbose_name = "Motivatsiya"
        verbose_name_plural = "Motivatsiyalar"
        ordering = ['order', 'id']
        indexes = [
            models.Index(fields=['gender', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.text[:50]}... ({self.get_gender_display()})"



class UserStory(models.Model):
    """
    Kunlik User Story (Rasm + AI Tavsiya)
    
    ✅ ADMIN PANEL DA KO'RINADI
    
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
        help_text="24 soatdan keyin",
        blank=True,
        null=True
    )
    
    class Meta:
        verbose_name = "Kunlik Story"
        verbose_name_plural = "Kunlik Storylar"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        status = "🟢" if self.is_active else "⚪"
        return f"{status} {self.user.get_full_name()} - {self.created_at.strftime('%d.%m.%Y %H:%M')}"
    
    def is_expired(self):
        """24 soat o'tdimi?"""
        if not self.expires_at:
            return False
        return timezone.now() >= self.expires_at
    
    def save(self, *args, **kwargs):
        """Yangi yaratilganda expires_at ni set qilish"""
        if not self.pk and not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=24)
        super().save(*args, **kwargs)
    
    def deactivate_if_expired(self):
        """Agar vaqt o'tgan bo'lsa deactivate qilish"""
        if self.is_expired() and self.is_active:
            self.is_active = False
            self.save(update_fields=['is_active'])
            return True
        return False
    
    @property
    def time_remaining_hours(self):
        """Qolgan soatlar"""
        if not self.expires_at or self.is_expired():
            return 0
        
        remaining = self.expires_at - timezone.now()
        return round(remaining.total_seconds() / 3600, 1)