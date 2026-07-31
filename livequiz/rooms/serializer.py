from rest_framework.serializers import Serializer
from rest_framework import serializers
from .models import Room,players

class roomsviewserializer(serializers.ModelSerializer):
    class Meta:
        model=Room
        fields=['name','code','category']
        read_only_fields=["code",'category']

class playerserializer(serializers.ModelSerializer):
    user=serializers.CharField(source="user.username",read_only=True)
    class Meta:
        model=players
        fields=['user','role']
