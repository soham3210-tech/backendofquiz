from channels.generic.websocket import WebsocketConsumer
from asgiref.sync import async_to_sync
import json
from ques_ans.serializers import questionserializer
from ques_ans.models import Questions


class Quizconsumer(WebsocketConsumer):
    def connect(self):
        self.group_name=self.scope['url_route']['kwargs']['roomname']
        async_to_sync(self.channel_layer.group_add)(
            self.group_name,
            self.channel_name
            )
        self.accept()

    def receive(self,text_data):
        data=json.loads(text_data)
        if data['type']=='question1':
            value=self.btn_clicked()
            
        async_to_sync(self.channel_layer.group_send)(
            self.group_name,
            {'type':'quiz_message','message':value}
        )

    def quiz_message(self,para):
        self.send(text_data=json.dumps({'data': para['message']}))

    def disconnect(self, code):
        async_to_sync(self.channel_layer.group_discard)(
            self.group_name,
            self.channel_name
        )

    def btn_clicked(self):
        data=Questions.objects.get(id=1)
        serializer=questionserializer(data)
        return serializer.data                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      

    def update_lobby(self,data):
        self.send(text_data=json.dumps({
            'message': data
        }))

    def game_started(self,para):
        self.send(text_data=json.dumps({'message': para}))
