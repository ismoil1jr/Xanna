from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import RegisterSerializer


class RegisterAPIView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response({
            "message": "Registered successfully",
            "user_id": user.id,
            "is_paid": user.is_paid,
            "next_step": "payment_required"
        }, status=status.HTTP_201_CREATED)
