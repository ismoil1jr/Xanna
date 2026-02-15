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