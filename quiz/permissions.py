from rest_framework.permissions import BasePermission
from .models import *

class IsQuizMember(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.created_by == request.user or request.user in obj.allowed_students.all()

    def has_permission(self, request, view):
        return True

class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.is_authenticated and request.user.role == 'student'
