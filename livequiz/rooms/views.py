from django.shortcuts import render
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.generics import ListCreateAPIView
from rest_framework.permissions import IsAuthenticated
from .serializer import roomsviewserializer,playerserializer
from .models import Room,players
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from ques_ans.models import Questions
from ques_ans.serializers import questionserializer

class roomsviews(ListCreateAPIView):
    queryset=Room.objects.all()
    serializer_class=roomsviewserializer
    permission_classes = [IsAuthenticated]

    def perform_create(self,serializer):
        roomins=serializer.save(host=self.request.user,status='ST')
        players.objects.create(room=roomins,user=self.request.user)
        # this .save does calls the  create in the serializer if written the create fun 

class joinroomviews(APIView):
    permission_classes = [IsAuthenticated]
    def post(self,request):
        get_code=request.query_params.get('code')
        if not Room.objects.filter(code=get_code).exists():
            return Response({'message':'the room not found !'},status=400)

        # Check if user is already in THIS specific room
        if players.objects.filter(user=request.user, room__code=get_code).exists():
            serializer = roomsviewserializer(Room.objects.filter(code=get_code).first())
            return Response({'message':'already in room', 'room': serializer.data},status=200)

        strting_room=Room.objects.filter(code=get_code,status='ST')
        running_room=Room.objects.filter(code=get_code,status='R')
        stopped_room=Room.objects.filter(code=get_code,status='S')
        strting_room_ins=strting_room.first()
        running_room_ins=running_room.first()

        if strting_room.exists():
            if strting_room_ins.players.count()<4:
                players.objects.create(room=strting_room_ins,user=request.user)
            else:
                players.objects.create(room=strting_room_ins,user=request.user,role="spectator")
            self.sent_data(get_code)
            serializer = roomsviewserializer(strting_room_ins)
            return Response({'message':'joined successfully', 'room': serializer.data},status=200)

        elif running_room.exists():
            players.objects.create(room=running_room_ins,user=request.user,role="spectator")
            serializer = roomsviewserializer(running_room_ins)
            return Response({'message':'joined as spectator', 'room': serializer.data},status=200)

        elif stopped_room.exists():
            return Response({'message':'room not found or ended'},status=400)

        return Response({'message':'code exists'},status=200)

    def sent_data(self,roomcode):
            channel_layer=get_channel_layer()
            player=players.objects.filter(room__code=roomcode)
            serializer=playerserializer(player,many=True)
            value=serializer.data
            async_to_sync(channel_layer.group_send)(
                roomcode,
                {
                    'type':'update_lobby',
                    'data': value
                }
            )

class startroomviews(APIView):
    permission_classes = [IsAuthenticated]
    def post(self,request):
        room=Room.objects.filter(host=request.user).first()
        if room is None:
            return Response(
                {"error": "No room found"},
                status=404
            )
        room.status='R'
        room.save()
        roomcode=room.code
        print(roomcode)
        self.send_questions(roomcode)
        return Response('connection sucessful')

    def send_questions(self,roomcode):
        channel_layer=get_channel_layer()
        room=Room.objects.filter(code=roomcode).first()
        question=Questions.objects.filter(quiz__category=room.category).order_by("?")[:5]
        serializer=questionserializer(question,many=True)
        value=serializer.data
        async_to_sync(channel_layer.group_send)(
            roomcode,
            {
                'type': 'game_started',
                'data':value
            }
        )

class endroomviews(APIView):
    permission_classes = [IsAuthenticated]
    def post(self,request):
        roomins=Room.objects.filter(host=request.user).first()
        if roomins is None:
            return Response({"message": "No room found"}, status=404)
        roomins.status = 'S'
        roomins.ended_at = timezone.now()
        roomins.save()
        return Response({'message': 'room ended successfully'}, status=200)

class leaveroomview(APIView):
    permission_classes = [IsAuthenticated]
    def post(self,request):
        playerins=players.objects.filter(user=request.user).first()
        if playerins is None:
            return Response('no such player found')
        playerins.delete()
        return Response('room leaved sucessfully')