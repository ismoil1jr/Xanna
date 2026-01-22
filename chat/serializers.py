from rest_framework import serializers
from .models import Category, ChatSession, Message


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = (
            "id",
            "sender",
            "text",
            "image",
            "created_at",
        )
        read_only_fields = ("sender", "created_at")


class ChatSessionSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = ChatSession
        fields = (
            "id",
            "category",
            "created_at",
            "messages",
        )


class MessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ("text", "image")
