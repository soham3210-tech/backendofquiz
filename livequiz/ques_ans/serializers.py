from rest_framework import serializers
from .models import Quiz,Questions,Choices

# class quizviewserializer(serializers.ModelSerializer):
#     class Meta:
#         model=Quiz
#         fields='__all__'

class choicesserializer(serializers.ModelSerializer):
    class Meta:
        model=Choices
        fields=['choice','is_correct']

class questionserializer(serializers.ModelSerializer):
    choices=choicesserializer(many=True)
    # quiz=quizviewserializer()
    class Meta:
        model=Questions
        fields=['quiz','question','image','choices']

