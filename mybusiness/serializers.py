from rest_framework import serializers
from django.utils import timezone
from .models import MyBusiness
from tariffs.models import ClientTariff


class MyBusinessSerializer(serializers.ModelSerializer):

    class Meta:
        model = MyBusiness
        fields = ['id', 'text', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate(self, attrs):
        user = self.context['request'].user

        # 1. Faqat 1 marta yozish mumkin
        if MyBusiness.objects.filter(user=user).exists():
            raise serializers.ValidationError(
                "Siz allaqachon biznesingizni yuborgansiz. Faqat 1 marta yozish mumkin."
            )

        # 2. Faqat aktiv obunali user
        now = timezone.now()
        has_active = ClientTariff.objects.filter(
            user=user,
            status='active',
            expires_at__gte=now
        ).exists()

        if not has_active:
            raise serializers.ValidationError(
                "Biznes qo'shish uchun aktiv obuna kerak."
            )

        return attrs

    def create(self, validated_data):
        return MyBusiness.objects.create(
            user=self.context['request'].user,
            **validated_data
        )