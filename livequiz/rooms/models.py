from django.db import models
import random,string
from accounts.models import User


def room_code_generator():
    room_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return room_code


class Room(models.Model):
    STATUS={
        ('R','running'),
        ('S','stop'),
    }
    name=models.CharField(max_length=15)
    code=models.CharField(default=room_code_generator)
    host=models.ForeignKey(User,on_delete=models.CASCADE)
    status=models.CharField(choices=STATUS)
    created_at=models.DateTimeField()
    started_at=models.DateTimeField(blank=True,null=True)
    ended_at=models.DateTimeField(blank=True,null=True)

class players(models.Model):
    room=models.ForeignKey(Room,on_delete=models.CASCADE)
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    score=models.IntegerField()
    joined_at=models.DateTimeField()
    left_at=models.DateTimeField(blank=True,null=True)


    