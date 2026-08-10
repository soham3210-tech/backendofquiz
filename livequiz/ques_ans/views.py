from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListCreateAPIView, ListAPIView
from rest_framework.permissions import IsAuthenticated
from .serializers import questionserializer
from .models import Quiz, Questions

class QuizListView(ListAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Quiz.objects.all()
    serializer_class = questionserializer

    def get(self, request):
        quizzes = Quiz.objects.all()
        quiz_data = []
        for quiz in quizzes:
            question_count = Questions.objects.filter(quiz=quiz).count()
            quiz_data.append({
                'id': quiz.id,
                'title': quiz.title,
                'category': quiz.get_category_display(),
                'question_count': question_count,
                'created_at': quiz.created_at
            })
        return Response(quiz_data)
