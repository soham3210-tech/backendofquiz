from django.db import models
import random,string
from accounts.models import User

def room_code_generator():
    room_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return room_code

class Room(models.Model):
    STATUS=[
        ('R','running'),
        ('ST','starting'),
        ('S','stop'),
    ]
    name=models.CharField(max_length=15)
    code=models.CharField(default=room_code_generator)
    host=models.ForeignKey(User,on_delete=models.CASCADE)
    category=models.CharField(max_length=5,default='')
    status=models.CharField(choices=STATUS)
    created_at=models.DateTimeField(auto_now_add=True)
    started_at=models.DateTimeField(blank=True,null=True)
    ended_at=models.DateTimeField(blank=True,null=True)

    def __str__(self):
        return self.name

class players(models.Model):
    room=models.ForeignKey(Room,on_delete=models.CASCADE,related_name='players')
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    score=models.IntegerField(default=0)
    role=models.CharField(default='player')
    joined_at=models.DateTimeField(auto_now_add=True)   
    left_at=models.DateTimeField(blank=True,null=True)