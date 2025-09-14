from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import get_object_or_404
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.response import Response

from users.permissions import *
from .permissions import *
from .serializers import *
from .models import *


class QuizViewSet(ModelViewSet):
    queryset = Quiz.objects.all()

    def get_permissions(self):
        if self.request.user.role == 'admin':
            return [IsAdmin()]

        if self.action == 'add_question':
            return [IsTeacher()]
        elif self.action == 'details':
            return [IsCreatorOrAllowedStudent()]
        elif self.action in ['list', 'retrieve']:
            return [IsCreatorOrAllowedStudent()]
        else:
            return [IsTeacher()]

    def get_serializer_class(self):
        if self.action == 'add_question':
            return QuestionAddForQuizSerializer
        elif self.action == 'details':
            return QuizDetailsSerializer
        elif self.action in ['list', 'retrieve']:
            return QuizSafeSerializer
        else:
            return QuizSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


    @action(detail=True, methods=['post'], url_path='add-question')
    def add_question(self, request, pk):
        quiz = get_object_or_404(Quiz, pk=pk)
        if quiz.created_by != request.user:
            raise PermissionDenied("This quiz is not allowed to add questions")
        serializer = QuestionAddForQuizSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(
                quiz=quiz,
            )
            response = {
                'success': True,
                'data': serializer.data,
            }
            return Response(response, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def details(self, request, pk):
        quiz = get_object_or_404(Quiz, pk=pk)
        serializer = QuizDetailsSerializer(quiz)
        return Response(serializer.data)

class SubmissionViewSet(ModelViewSet):
    queryset = Submission.objects.all()

    def get_serializer_class(self):
        if self.action == 'details':
            return SubmissionDetailsSerializer
        elif self.action in ['list', 'retrieve']:
            return SubmissionSafeSerializer
        return SubmissionSerializer


    @action(detail=True, methods=['post'], url_path='add-submission')
    def add_submission(self, request,pk):
        quiz = get_object_or_404(Quiz, pk=pk)

        if not quiz.allowed_students.filter(pk=request.user.pk).exists():
            raise PermissionDenied("You are not allowed to submit this quiz")

        serializer = SubmissionDetailsSerializer(submission)
        return Response(
            {"success": True, "data": serializer.data},
            status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=['get'])
    def details(self, request,pk):
        submission = get_object_or_404(Submission, pk=pk)
        serializer = self.get_serializer(submission)
        return Response(serializer.data)
