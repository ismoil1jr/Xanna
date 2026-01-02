from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.utils.translation import gettext_lazy as _
from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    first_name = models.CharField(
        max_length=100,
        verbose_name=_("First name / Ism")
    )
    last_name = models.CharField(
        max_length=100,
        verbose_name=_("Last name / Familiya")
    )
    phone_number = models.CharField(
        max_length=20,
        unique=True,
        verbose_name=_("Phone number / Telefon raqam")
    )
    is_paid = models.BooleanField(
        default=False,
        verbose_name=_("Payment status / To‘lov qilingan")
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_("Active / Faol")
    )
    is_staff = models.BooleanField(
        default=False,
        verbose_name=_("Staff / Admin")
    )
    date_joined = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Date joined / Ro‘yxatdan o‘tgan sana")
    )

    objects = UserManager()

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        verbose_name = _("User / Foydalanuvchi")
        verbose_name_plural = _("Users / Foydalanuvchilar")

    def __str__(self):
        return self.phone_number
