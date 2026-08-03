from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import async_to_sync
import json
from ques_ans.serializers import player_ansserializer
from ques_ans.models import Questions,Choices,player_ans
import asyncio
import time
from .models import players,Room
from channels.db import database_sync_to_async

class Quizconsumer(AsyncWebsocketConsumer):
    events={}
    current_question={}
    question_start_time={}
    
    async def connect(self):
        self.group_name=self.scope['url_route']['kwargs']['roomname']
        self.user=self.scope['user']
        if self.user.is_anonymous:
            await self.close()
            return
        if self.group_name not in Quizconsumer.events:
            Quizconsumer.events[self.group_name]=asyncio.Event()
        self.event=Quizconsumer.events[self.group_name]
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
            )
        await self.accept()
        if self.group_name in Quizconsumer.current_question:
                    start = Quizconsumer.question_start_time[self.group_name]
                    elapsed = time.monotonic() - start
                    remaining = max(0.0, 15.0 - elapsed)
                    await self.send(text_data=json.dumps(
                        {
                            'type':'quessent',
                            'message':Quizconsumer.current_question[self.group_name],
                            'time_left': remaining 
                        }
                    ))

    async def receive(self,text_data):
        data=json.loads(text_data)
        if data['type']=='ans':
            if await self.spectator() is True:
                return
            await self.btn_clicked(data)

    @database_sync_to_async
    def spectator(self):
        if players.objects.filter(user=self.user,room=self.roomins(),role='spectator').exists():
            return True

        
    async def quiz_message(self,para):
        await self.send(text_data=json.dumps({'data': para['message']}))

    async def disconnect(self, code):
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def game_loop(self):
        data=self.paradata
        await asyncio.sleep(4)
        for i in range(5):
            await asyncio.sleep(2)
            Quizconsumer.current_question[self.group_name] = data[i]
            Quizconsumer.question_start_time[self.group_name] = time.monotonic()
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type':'quessent',
                    'message':data[i],
                    'time_left': 15
                }
            )
            try:
                await asyncio.wait_for(
                self.event.wait(),
                timeout=15
                )#wait until the event.set() or just continue after the 15s passed
            except asyncio.TimeoutError:
                pass  # Nobody answered in time
            self.event.clear()
            print(time.strftime("%H:%M:%S"), "Sending player choices")
            await self.player_choices(data[i]['id'])
            await asyncio.sleep(2)
        await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'game_status',
                    'message': 'ended'
                }
            )

    async def quessent(self,event):
        await self.send(text_data=json.dumps({'message':event}))

    @database_sync_to_async
    def answers_check(self):
        questionins=Questions.objects.filter(id=self.quesid).first()
        player_ans.objects.create(room=self.roomins(),question=questionins,player=self.playerins(),has_answered=True,choice=self.choiceid)
        no_of_ans_given=player_ans.objects.filter(room=self.roomins(),question=questionins,has_answered=True).count()
        no_of_players=players.objects.filter(room=self.roomins()).count()
        print(no_of_ans_given)
        print(no_of_players)
        if no_of_ans_given==no_of_players:
            self.event.set()
        
    def playerins(self):
        playerins=players.objects.filter(user=self.user).first()
        return playerins
    
    def roomins(self):
        roomcode=self.group_name
        roomins=Room.objects.filter(code=roomcode).first()
        return roomins
    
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
        await self.answers_check()
        await self.score_cal()


    async def update_lobby(self,data):
        await self.send(text_data=json.dumps({
            'message': data
        }))


    @database_sync_to_async
    def is_host(self):
        return self.user == self.roomins().host    

    async def game_started(self, para):
        if not await self.is_host():
            return
        
        await self.channel_layer.group_send(
        self.group_name,
        {
            'type': 'game_status',
            'message': 'started'
        }
    )
        self.paradata = para['data']
        asyncio.create_task(self.game_loop())

        
    async def game_status(self,para):
        await self.send(text_data=json.dumps({'message':para['message']}))

    @database_sync_to_async
    def get_player_choices_data(self,para):
        quesins=Questions.objects.filter(id=para).first()
        data=player_ans.objects.filter(room=self.roomins(),question=quesins,has_answered=True)
        if data.exists():       
            serializer = player_ansserializer(data, many=True)
            return serializer.data
        else:
            return "no one answered"

    async def player_choices(self,data):
        result = await self.get_player_choices_data(data)
        await self.channel_layer.group_send(
            self.group_name,
            {
                'type': 'playerchoices',
                'message':result
            }
        )
    async def playerchoices(self,event):
        await self.send(text_data=json.dumps({'message': event}))
