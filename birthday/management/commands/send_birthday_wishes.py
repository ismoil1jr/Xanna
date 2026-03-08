# birthday/management/commands/send_birthday_wishes.py

from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from birthday.models import BirthdayWish
from birthday.fcm_service import send_birthday_notification
import random

User = get_user_model()


class Command(BaseCommand):
    help = "Bugun tug'ilgan kunli userlarga tabrik yuboradi"

    TEMPLATES = [
        "🎂 Hurmatli {name}! Bugun sizning tug'ilgan kuningiz! XANNA jamoasi sizni chin dildan tabrikleydi! Hayotingiz go'zal, sog'lig'ingiz mustahkam bo'lsin! 🌸",
        "🎉 {name}, tug'ilgan kun muborak! Bugun siz uchun eng ajoyib kun bo'lsin. XANNA har doim yoningizda! 💕",
        "✨ Aziz {name}! Tug'ilgan kuningiz qutlug' bo'lsin! Barcha orzularingiz ushalsin! 🎀",
        "🌷 {name}! Bugun sizning bayramingiz! XANNA sizi sevadi va doim qo'llab-quvvatlaydi! 🎊",
        "🥳 Tug'ilgan kun bilan, {name}! Siz ajoyib insonsiz. Bugun faqat yaxshi narsalar bo'lsin! 💝",
    ]

    def handle(self, *args, **options):
        today = timezone.now().date()
        self.stdout.write(f"Sana: {today} — tug'ilgan kun tekshiruvi boshlanmoqda...")

        birthday_users = User.objects.filter(
            birth_date__month=today.month,
            birth_date__day=today.day,
            is_active=True
        )

        self.stdout.write(f"Topildi: {birthday_users.count()} ta user")

        sent = 0
        for user in birthday_users:
            if BirthdayWish.objects.filter(user=user, year=today.year).exists():
                self.stdout.write(f"  ⏭ {user.phone_number} — allaqachon yuborilgan")
                continue

            name    = user.get_full_name() or 'Aziz foydalanuvchi'
            message = random.choice(self.TEMPLATES).format(name=name)

            BirthdayWish.objects.create(
                user=user, message=message, year=today.year
            )

            push_count = send_birthday_notification(user)

            self.stdout.write(
                f"  ✓ {user.phone_number} — tabrik saqlandi, "
                f"{push_count} ta push yuborildi"
            )
            sent += 1

        self.stdout.write(
            self.style.SUCCESS(f"Tugadi: {sent} ta userga tabrik yuborildi.")
        )