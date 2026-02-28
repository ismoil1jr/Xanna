# ============================================
# users/models.py
# ============================================
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User modeli.
    
    Login: phone_number + password
    """
    
    GENDER_CHOICES = (
        ("male", "Erkak"),
        ("female", "Ayol"),
    )

    LANG_CHOICES = (
        ("uz", "O'zbek"),
        ("ru", "Русский"),
    )

    # ==========================================
    # ASOSIY MAYDONLAR
    # ==========================================
    # phone_number - blank=True, null=True, unique=True

    phone_number = models.CharField(
        max_length=20,
        unique=True,
        blank=False,  # ← MAJBURIY
        null=False,   # ← MAJBURIY
        verbose_name="Telefon raqam",
        help_text="Format: +998XXXXXXXXX"
    )
    
    # email - unique=True qo'shing
    email = models.EmailField(
        max_length=255,
        unique=False,
        blank=True,
        null=True,
        verbose_name="Email"
    )

    first_name = models.CharField(
        max_length=100,
        verbose_name="Ism"
    )
    
    last_name = models.CharField(
        max_length=100,
        verbose_name="Familiya"
    )

    # ==========================================
    # PROFIL
    # ==========================================
    profile_image = models.ImageField(
        upload_to="profiles/%Y/%m/",
        blank=True,
        null=True,
        verbose_name="Profil rasmi"
    )

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        blank=True,
        null=True,
        verbose_name="Jinsi"
    )

    birth_date = models.DateField(
        blank=True,
        null=True,
        verbose_name="Tug'ilgan kun"
    )

    language = models.CharField(
        max_length=5,
        choices=LANG_CHOICES,
        default="uz",
        verbose_name="Til"
    )

    # ==========================================
    # STATUS
    # ==========================================
    is_active = models.BooleanField(
        default=True,
        verbose_name="Aktiv"
    )
    
    is_staff = models.BooleanField(
        default=False,
        verbose_name="Xodim"
    )

    # ==========================================
    # VAQT
    # ==========================================
    date_joined = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Ro'yxatdan o'tgan"
    )
    
    last_login = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name="Oxirgi kirish"
    )

    # ✅ ADD THIS FIELD:
    referred_by = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name='Referral kod',
        help_text='Qaysi blogger orqali ro\'yxatdan o\'tdi'
    )


    # ==========================================
    # MANAGER & CONFIG
    # ==========================================
    objects = UserManager()

    USERNAME_FIELD = "phone_number"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.get_full_name()} ({self.phone_number})"
    
    def get_full_name(self):
        """To'liq ism"""
        return f"{self.first_name} {self.last_name}".strip()
    
    def get_short_name(self):
        """Qisqa ism"""
        return self.first_name
    
    @property
    def age(self):
        """Yoshni hisoblash"""
        if self.birth_date:
            from datetime import date
            today = date.today()
            return today.year - self.birth_date.year - (
                (today.month, today.day) < (self.birth_date.month, self.birth_date.day)
            )
        return None
    
class Kontent(models.Model):
    """
    Kontent modeli - Blog/News
    
    Admin qo'yishi mumkin:
    - Media file (Rasm YOKI Video) - bitta field!
    - Title
    - Description
    - Social links
    """
    
    # ✅ BITTA FIELD - rasm ham video ham!
    media = models.FileField(
        upload_to="kontent/%Y/%m/",
        verbose_name="Media (Rasm yoki Video)",
        help_text="Rasm: JPG, PNG, WEBP | Video: MP4, MOV, AVI"
    )
    
    # Content
    title = models.CharField(
        max_length=355,
        verbose_name="Sarlavha"
    )
    
    description = models.TextField(
        verbose_name="Tavsif"
    )
    
    # Timestamp
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Yaratilgan vaqti"
    )
    
    # Social links
    telegram_link = models.URLField(
        blank=True,
        null=True,
        verbose_name="Telegram havolasi"
    )
    
    instagram_link = models.URLField(
        blank=True,
        null=True,
        verbose_name="Instagram havolasi"
    )
    
    youtube_link = models.URLField(
        blank=True,
        null=True,
        verbose_name="YouTube havolasi"
    )
    
    class Meta:
        verbose_name = "Kontent"
        verbose_name_plural = "Kontentlar"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    @property
    def is_video(self):
        """Check if media is video"""
        if not self.media:
            return False
        
        video_extensions = ['.mp4', '.mov', '.avi', '.mkv', '.webm']
        return any(self.media.name.lower().endswith(ext) for ext in video_extensions)
    
    @property
    def is_image(self):
        """Check if media is image"""
        if not self.media:
            return False
        
        image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
        return any(self.media.name.lower().endswith(ext) for ext in image_extensions)
    
    @property
    def media_type(self):
        """Get media type"""
        if self.is_video:
            return 'video'
        elif self.is_image:
            return 'image'
        return 'unknown'





