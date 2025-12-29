# users/serializers.py
from rest_framework import serializers
from .models import User

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=4)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'phone', 'password')

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
