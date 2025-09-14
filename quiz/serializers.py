from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import *

User = get_user_model()


class UserForQuizSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name')


class QuizSafeSerializer(serializers.ModelSerializer):
    created_by = UserForQuizSerializer(read_only=True, many=False)
    allowed_students = UserForQuizSerializer(read_only=True, many=True)

    class Meta:
        model = Quiz
        fields = "__all__"


class QuizSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quiz
        fields = "__all__"

        extra_kwargs = {
            'created_by': {'read_only': True},
        }


class AnswerOptionForQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnswerOption
        fields = ['id', 'text', 'is_correct']


class QuestionAddForQuizSerializer(serializers.ModelSerializer):
    answer_options = AnswerOptionForQuestionSerializer(many=True)

    class Meta:
        model = Question
        fields = ['id', 'quiz', 'text', 'answer_options']

        extra_kwargs = {
            'quiz': {'read_only': True},
        }

    def create(self, validated_data):
        answer_options = validated_data.pop('answer_options')
        question = Question.objects.create(**validated_data)

        for answer_option in answer_options:
            AnswerOption.objects.create(question=question, **answer_option)
        return question


class QuestionForQuizDetailsSerializer(serializers.ModelSerializer):
    answer_options = AnswerOptionForQuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = [
            'id', 'quiz', 'text', 'answer_options'
        ]


class QuizDetailsSerializer(QuizSafeSerializer):
    questions = QuestionForQuizDetailsSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = [
            'id', 'title', 'start_time', 'end_time', 'is_active', 'created_by', 'allowed_students', 'questions'
        ]



class StudentAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentAnswer
        fields = ['id', 'question', 'selected_option']

class StudentAnswerDetailSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(source='question.text', read_only=True)
    selected_text = serializers.CharField(source='selected_option.text', read_only=True)
    is_correct = serializers.SerializerMethodField()

    class Meta:
        model = StudentAnswer
        fields = ['question_text', 'selected_text', 'is_correct']

    def get_is_correct(self, obj):
        return obj.selected_option.is_correct

class SubmissionSafeSerializer(serializers.ModelSerializer):
    student = serializers.StringRelatedField(read_only=True)
    quiz = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Submission
        fields = ['id', 'quiz', 'student', 'submitted_at']


    def validate(self, data):
        user = self.context['request'].user
        if Submission.objects.filter(quiz=data['quiz'], student=user).exists():
            raise serializers.ValidationError("Siz bu testni allaqachon yechgansiz.")
        if not data['quiz'].allowed_students.filter(id=user.id).exists():
            raise serializers.ValidationError("Siz ushbu testda ishtirok etolmaysiz.")
        return data

    def create(self, validated_data):
        user = self.context['request'].user
        answers_data = validated_data.pop('answers')
        submission = Submission.objects.create(student=user, **validated_data)

        for answer in answers_data:
            StudentAnswer.objects.create(
                submission=submission,
                question=answer['question'],
                selected_option=answer['selected_option']
            )
        return submission


class SubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = ['id', 'quiz', 'student', 'submitted_at']


class SubmissionDetailsSerializer(SubmissionSafeSerializer):
    quiz = serializers.StringRelatedField()
    answers = StudentAnswerDetailSerializer(many=True)
    total_correct = serializers.SerializerMethodField()
    total_questions = serializers.SerializerMethodField()
    score_percent = serializers.SerializerMethodField()

    class Meta:
        model = Submission
        fields = ['id', 'quiz', 'submitted_at', 'answers', 'total_correct', 'total_questions', 'score_percent']

    def get_total_correct(self, obj):
        return obj.answers.filter(selected_option__is_correct=True).count()

    def get_total_questions(self, obj):
        return obj.answers.count()

    def get_score_percent(self, obj):
        total = self.get_total_questions(obj)
        correct = self.get_total_correct(obj)
        return round((correct / total) * 100, 2) if total > 0 else 0.0