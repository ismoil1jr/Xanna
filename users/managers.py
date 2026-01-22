# ============================================
# users/managers.py
# ============================================
from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):
    
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError("Telefon raqam kiritilishi shart")
        
        phone_number = self.normalize_phone(phone_number)
        
        if not extra_fields.get('first_name'):
            raise ValueError("Ism kiritilishi shart")
        if not extra_fields.get('last_name'):
            raise ValueError("Familiya kiritilishi shart")
        
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_verified', True)
        
        return self.create_user(phone_number, password, **extra_fields)
    
    @staticmethod
    def normalize_phone(phone_number):
        phone = phone_number.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
        
        if not phone.startswith("+"):
            if phone.startswith("998"):
                phone = "+" + phone
            else:
                phone = "+998" + phone
        
        return phone