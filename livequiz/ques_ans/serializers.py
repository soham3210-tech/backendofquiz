from rest_framework import serializers
from .models import Quiz,Questions,Choices,player_ans

# class quizviewserializer(serializers.ModelSerializer):
#     class Meta:
#         model=Quiz
#         fields='__all__'

class choicesserializer(serializers.ModelSerializer):
    class Meta:
        model=Choices
        fields=['id','choice']

class questionserializer(serializers.ModelSerializer):
    option=choicesserializer(many=True,source='choices')
    # this in source=choices the choices is the related name in the model Choices
    # quiz=quizviewserializer()
    class Meta:
        model=Questions
        fields=['id','question','image','option']

class player_ansserializer(serializers.ModelSerializer):
    player=serializers.CharField(source='player.user.username',read_only=True)
    score=serializers.CharField(source='player.score',read_only=True)
    class Meta:
        model=player_ans
        fields='__all__'
        read_only_fields=['player','question','choice','score']
