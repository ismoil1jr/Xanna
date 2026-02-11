# ============================================
# tariffs/serializers.py
# ============================================
from rest_framework import serializers
from .models import Tariff, ClientTariff
from django.utils import timezone


class TariffListSerializer(serializers.ModelSerializer):
    """
    Tariflar ro'yxati
    """
    price_formatted = serializers.SerializerMethodField()
    duration_text = serializers.SerializerMethodField()
    purchase_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Tariff
        fields = [
            'id',
            'name',
            'price',
            'price_formatted',
            'duration_days',
            'duration_text',
            'purchase_url',
        ]
    
    def get_price_formatted(self, obj):
        return f"{obj.price:,.0f} so'm"
    
    def get_duration_text(self, obj):
        days = obj.duration_days
        if days == 1:
            return "1 kun"
        elif days == 7:
            return "1 hafta"
        elif days == 30:
            return "1 oy"
        elif days == 90:
            return "3 oy"
        elif days == 180:
            return "6 oy"
        elif days == 365:
            return "1 yil"
        return f"{days} kun"
    
    def get_purchase_url(self, obj):
        """Sotib olish sahifasiga URL"""
        return f"/api/tariffs/{obj.id}/purchase/"


class MySubscriptionSerializer(serializers.ModelSerializer):
    """Userning aktiv obunasi"""
    tariff_name = serializers.CharField(source='tariff.name', read_only=True)
    tariff_price = serializers.DecimalField(
        source='tariff.price', 
        max_digits=12, 
        decimal_places=2, 
        read_only=True
    )
    days_remaining = serializers.SerializerMethodField()
    is_expiring_soon = serializers.SerializerMethodField()
    status_text = serializers.SerializerMethodField()
    
    class Meta:
        model = ClientTariff
        fields = [
            'id',
            'tariff_name',
            'tariff_price',
            'created_at',
            'expires_at',
            'days_remaining',
            'is_expiring_soon',
            'status_text',
            'status',
        ]
    
    def get_days_remaining(self, obj):
        if obj.expires_at:
            remaining = (obj.expires_at - timezone.now()).days
            return max(remaining, 0)
        return 0
    
    def get_is_expiring_soon(self, obj):
        days = self.get_days_remaining(obj)
        return 0 < days <= 3
    
    def get_status_text(self, obj):
        days = self.get_days_remaining(obj)
        if days <= 0:
            return "Muddati tugagan"
        elif days == 1:
            return "Bugun tugaydi!"
        elif days <= 3:
            return f"{days} kun qoldi - tez uzaytiring!"
        return f"{days} kun qoldi"