from django.shortcuts import render
from django.db import models
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .serializers import signupserializer,loginviewserializer,resetpwstokenserializer,resetpwsviewserializer
from .utils import mail_verification,resetpwsmail
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from .tokens import verifytoken,resettoken
from rest_framework_simplejwt.exceptions import TokenError
from .models import User
from rooms.models import players

class signupview(APIView):
    def post(self,request):
        print(request.data)
        serializer=signupserializer(data=request.data)
        if serializer.is_valid():
            user=serializer.save()
            return Response(
                {
                    'message': 'Account created successfully',
                },
                status=201
            )
        return Response(serializer.errors,status=400)


class loginview(TokenObtainPairView):
    serializer_class=loginviewserializer


class verifyemail(APIView):
    def get(self,request,token):
        try:
            tokens=verifytoken(token)
            uid=tokens['user_id']
            user=User.objects.filter(id=uid).first()
            user.is_active=True
            user.save()
            # refreshtok=RefreshToken.for_user(user)
            # access=str(refreshtok.access_token)
            # refresh=str(refreshtok)
            return Response({
                'message':'sucessfully verified',
                # 'access': access,
                # 'refresh': refresh,
            },status=200,)

        except TokenError:
            return Response(
                {
                    "status": "INVALID_TOKEN",
                    "message": "Invalid or expired verification link."
                },
                status=400,
                )

class resetpwstokenview(APIView):
    def post(self,request,token):
        try:
            tokens=resettoken(token)
            uid=tokens['user_id']
            user=User.objects.filter(id=uid).first()
            serializer=resetpwstokenserializer(instance=user,data=request.data)
            if serializer.is_valid():
                user=serializer.save()
                return Response('password changed sucessfully',status=201)
            return Response(serializer.errors,status=400)
        except TokenError:
            return Response(
                {
                    "status": "INVALID_TOKEN",
                    "message": "Invalid or expired verification link."
                },
                status=400,
                )

class resetpwsview(APIView):
    def post(self,request):
        serializer=resetpwsviewserializer(data=request.data)
        if serializer.is_valid():
            resetpwsmail(serializer.validated_data['email'])
            return Response('check the mail',status=200)
        return Response(serializer.errors,status=400)

class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        player_instances = players.objects.filter(user=user)

        total_score = sum(p.score for p in player_instances)
        quizzes_played = player_instances.count()
        avg_score = int(total_score / quizzes_played) if quizzes_played > 0 else 0

        # Calculate rank (simplified - just count users with higher scores)
        all_scores = players.objects.values('user').annotate(total=models.Sum('score')).order_by('-total')
        rank = 1
        for item in all_scores:
            if item['user'] == user.id:
                break
            rank += 1

        return Response({
            'username': user.username,
            'email': user.email,
            'total_score': total_score,
            'quizzes_played': quizzes_played,
            'average_score': avg_score,
            'rank': rank
        })
