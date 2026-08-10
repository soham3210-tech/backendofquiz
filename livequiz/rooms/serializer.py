from rest_framework.serializers import Serializer
from rest_framework import serializers
from .models import Room,players

class roomsviewserializer(serializers.ModelSerializer):
    host_username = serializers.CharField(source='host.username', read_only=True)
    host = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model=Room
        fields=['id','name','code','category','status','host','host_username','created_at']
        read_only_fields=["code", "host", "host_username", "status"]

class playerserializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    user_id = serializers.IntegerField(source="user.id", read_only=True)
    is_host = serializers.SerializerMethodField()

    class Meta:
        model=players
        fields=['id','username','user_id','role','score','is_host']

    def get_is_host(self, obj):
        return obj.room.host == obj.user
