from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Category, ChatSession, Message
from .serializers import (
    CategorySerializer,
    ChatSessionSerializer,
    MessageSerializer,
    MessageCreateSerializer,
)
from users.permissions import HasActiveSubscription


class CategoryListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        categories = Category.objects.filter(is_active=True)
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)


class StartChatAPIView(APIView):
    permission_classes = [IsAuthenticated, HasActiveSubscription]

    def post(self, request, category_slug):
        category = get_object_or_404(Category, slug=category_slug)

        # 🔥 SESSION NI USER O‘ZI OCHYAPTI
        session = ChatSession.objects.create(
            user=request.user,
            category=category
        )

        return Response({
            "session_id": session.id,
            "category": category.name
        })


class MessageCreateAPIView(APIView):
    permission_classes = [IsAuthenticated, HasActiveSubscription]

    def post(self, request, session_id):
        session = get_object_or_404(
            ChatSession,
            id=session_id,
            user=request.user
        )

        serializer = MessageCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 1️⃣ USER MESSAGE
        user_message = Message.objects.create(
            session=session,
            sender="user",
            text=serializer.validated_data.get("text", ""),
            image=serializer.validated_data.get("image")
        )

        # 2️⃣ AI MESSAGE (CATEGORY-BASED)
        ai_text = self.get_static_ai_reply(
            category_slug=session.category.slug,
            user_text=user_message.text
        )

        ai_message = Message.objects.create(
            session=session,
            sender="ai",
            text=ai_text
        )

        return Response({
            "user_message": MessageSerializer(user_message).data,
            "ai_message": MessageSerializer(ai_message).data
        })

    def get_static_ai_reply(self, category_slug, user_text):
        """
        Category-based static AI responses.
        """

        replies = {
            "gozallik": (
                "Salom 💖 Teringizdagi muammolar uy sharoitida to‘g‘ri parvarish "
                "bilan kamayishi mumkin. Agar xohlasangiz, kundalik skincare "
                "reja tuzib beraman."
            ),

            "fitness": (
                "Zo‘r! 💪 Agar hozir sport zaliga bora olmasangiz ham, "
                "uyda bajariladigan yengil mashqlar bilan boshlash mumkin. "
                "Qaysi joyni rivojlantirmoqchisiz?"
            ),

            "ovqat-taom": (
                "Mazali va foydali ovqatlanish juda muhim 🍲 "
                "Agar vazn tashlash yoki sog‘lom ovqatlanish maqsadingiz bo‘lsa, "
                "sizga mos menyu tavsiya qilaman."
            ),
        }

        # default fallback
        return replies.get(
            category_slug,
            "Salom! Men Xanna 💖 Savolingizni bemalol yozing."
        )



