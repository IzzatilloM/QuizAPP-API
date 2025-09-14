from rest_framework import serializers
from .models import *

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'first_name', 'last_name', 'email', 'role', 'date_joined')
        extra_kwargs = {'password': {'write_only': True}}


    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserSafeSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name', 'role', 'date_joined'
        )

class TeacherStudentChangeEmailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
             'id','email'
        )
        extra_kwargs = {
            'email': {
                'required':True
            }
        }

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=5)