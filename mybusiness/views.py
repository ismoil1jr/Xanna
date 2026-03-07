from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import MyBusiness
from .serializers import MyBusinessSerializer


class MyBusinessView(APIView):
    """
    GET  /api/mybusiness/  — o'z biznesini ko'rish (yozganmi yo'qmi)
    POST /api/mybusiness/  — biznes yozish (1 marta, aktiv obuna kerak)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            business = MyBusiness.objects.get(user=request.user)
            return Response({
                'success': True,
                'has_business': True,
                'text': business.text,
                'created_at': business.created_at,
            })
        except MyBusiness.DoesNotExist:
            return Response({
                'success': True,
                'has_business': False,
                'text': None,
            })

    def post(self, request):
        serializer = MyBusinessSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': "Biznesingiz muvaffaqiyatli yuborildi!",
            }, status=status.HTTP_201_CREATED)

        return Response({
            'success': False,
            'error': list(serializer.errors.values())[0][0]
                     if serializer.errors else "Xatolik"
        }, status=status.HTTP_400_BAD_REQUEST)