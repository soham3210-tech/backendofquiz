from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListCreateAPIView
from .serializers import questionserializer
from .models import Questions

# class quizview(APIView):
#     def get(self,request):
#         query=request.query_params.get('category')
#         data=Questions.objects.filter(quiz__category=query)
#         serializer=questionserializer(data,many=True)
#         return Response(serializer.data)   
     
