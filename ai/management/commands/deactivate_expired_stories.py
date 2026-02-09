# ============================================
# ai/management/commands/deactivate_expired_stories.py
# ============================================
from django.core.management.base import BaseCommand
from django.utils import timezone
from ai.models import UserStory


class Command(BaseCommand):
    help = 'Vaqti o\'tgan storylarni deactivate qilish'
    
    def handle(self, *args, **options):
        now = timezone.now()
        
        # Vaqti o'tgan faol storylar
        expired = UserStory.objects.filter(
            is_active=True,
            expires_at__lte=now
        )
        
        count = expired.update(is_active=False)
        
        self.stdout.write(
            self.style.SUCCESS(f'✅ {count} ta story deactivated')
        )



        