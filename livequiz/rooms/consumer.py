from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import async_to_sync
import json
from ques_ans.serializers import player_ansserializer
from ques_ans.models import Questions,Choices,player_ans
import asyncio
from .models import players,Room
from channels.db import database_sync_to_async

class Quizconsumer(AsyncWebsocketConsumer):
    event=asyncio.Event()
    
    async def connect(self):
        self.group_name=self.scope['url_route']['kwargs']['roomname']
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
            )
        await self.accept()

    async def receive(self,text_data):
        data=json.loads(text_data)
        if data['type']=='ans':
            await self.btn_clicked(data)
        
    async def quiz_message(self,para):
        await self.send(text_data=json.dumps({'data': para['message']}))

    async def disconnect(self, code):
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )
    async def game_loop(self):
        data=self.paradata
        for i in range(10):
            await asyncio.sleep(2)
            await self.send(text_data=json.dumps({'message':data[i]}))
            await asyncio.wait_for(
                self.event.wait(),timeout=15
            )#wait until the event.set() or just continue after the 15s passed
            self.event.clear()
            await self.player_choices()

    @database_sync_to_async
    def answers_check(self):
        roomcode=self.group_name
        self.roomins=Room.objects.filter(code=roomcode).first()
        self.questionins=Questions.objects.filter(id=self.quesid).first()
        player_ans.objects.create(room=self.roomins,question=self.questionins,player=self.playerins(),has_answered=True,choice=self.choiceid)
        no_of_ans_given=player_ans.objects.filter(room=self.roomins,question=self.questionins,has_answered=True).count()
        no_of_players=players.objects.filter(room=self.roomins)
        if no_of_ans_given==no_of_players:
            self.event.set()
        

    def playerins(self):
        self.user=self.scope['user']
        playerins=players.objects.filter(user=self.user).first()
        return playerins
    
    @database_sync_to_async 
    def score_cal(self):
        playerins=self.playerins()
        choiceins=Choices.objects.filter(id=self.choiceid).first()
        value=choiceins.is_correct
        if value==True:
            playerins.score+=10
            playerins.save()
        else:
            if playerins.score==0:
                pass
            else:
                playerins.score-=10
                playerins.save()
    
    async def btn_clicked(self,data):
        self.choiceid=data['choiceid'] 
        self.quesid=data['questionid']
        await self.score_cal()
        await self.answers_check()


    async def update_lobby(self,data):
        await self.send(text_data=json.dumps({
            'message': data
        }))

    async def game_started(self,para):
        self.paradata=para
        await self.send(text_data=json.dumps({'message': para['type']}))
        await asyncio.sleep(4)
        await self.game_loop()

    async def player_choices(self):
        data=player_ans.objects.filter(room=self.roomins,question=self.questionins,has_answered=True)
        serializer=player_ansserializer(data, many=True)
        await self.send({'message': serializer.data})
