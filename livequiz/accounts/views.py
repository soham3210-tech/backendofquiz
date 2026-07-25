from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import signupserializer,loginviewserializer,resetpwstokenserializer,resetpwsviewserializer
from .utils import mail_verification,resetpwsmail
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from .tokens import verifytoken,resettoken
from rest_framework_simplejwt.exceptions import TokenError
from .models import User

class signupview(APIView):
    def post(self,request):
        serializer=signupserializer(data=request.data)
        if serializer.is_valid():
            user=serializer.save()
            mail_verification(user)
            # refresh=RefreshToken.for_user(user)
            return Response(
                {
                    'message': 'check the email for the verification',
                    # 'access': str(refresh.access_token) ,
                    # 'refresh': str(refresh),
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
