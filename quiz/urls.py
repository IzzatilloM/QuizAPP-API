from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import *


quiz_router = DefaultRouter()
quiz_router.register('quizzes', QuizViewSet)
quiz_router.register('submissions', SubmissionViewSet)


urlpatterns = [
    path('', include(quiz_router.urls)),
]