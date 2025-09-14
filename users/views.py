from rest_framework.generics import *
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import  status

from .permissions import IsAdmin, IsTeacherOrStudent
from .serializers import  *
from .models import *

class RegisterAPIView(CreateAPIView):
    permission_classes = [AllowAny]

    queryset = User.objects.all()
    serializer_class = UserSerializer

class UserListAPIView(ListAPIView):
    permission_classes = [IsAdmin]

    queryset = User.objects.all()
    serializer_class = UserSafeSerializer

class MyAccountRetrieveAPIView(RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

class TeacherStudentChangeEmailAPIView(APIView):
    permission_classes = [IsTeacherOrStudent]

    def put(self, request):
        user = self.request.user
        serializer = TeacherStudentChangeEmailSerializer(user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            response = {
                "success":True,
                "message":"Email changed successfully",
                "new_email": serializer.data['email']
            }
            return Response(response)
        return Response({
            "success": False,
            "errors": serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )

class ChangePasswordAPIView(APIView):
    @swagger_auto_schema(
        request_body=ChangePasswordSerializer
    )
    def put(self, request):
        user = self.request.user
        serializer = ChangePasswordSerializer(user, data=request.data)
        if serializer.is_valid():
            if user.check_password(serializer.validated_data['old_password']):
                user.set_password(serializer.validated_data["new_password"])
                user.save()
                return Response({"success": True,"message": "Password changed successfully"})
            else:
                return Response({"success": False,"message": "Old password is incorrect!"}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"success":False,"errors": serializer.errors},status=status.HTTP_400_BAD_REQUEST)

