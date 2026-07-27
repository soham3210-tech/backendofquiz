from django.db import models
import random

def random_num():
    return random.random()

class Quiz(models.Model):
    CATEGORY={
        ('P','programming'),
        ('M','mathematics'),
        ('S','science'),
        ('G','geography'),
        ('Gk','general_knowledge'),

    }
    title=models.CharField(max_length=20)
    category=models.CharField(choices=CATEGORY)
    created_at=models.DateTimeField()

class Questions(models.Model):
    quiz=models.ForeignKey()
    random=models.CharField(data=random_num)
    questions=models.TextField(max_length=100)
    image=models.ImageField(upload_to='/photos')

class Choices(models.Model):
    question=models.ForeignKey(Questions,on_delete=models.CASCADE)
    choice=models.CharField(max_length=50)
    is_correct=models.BooleanField(default=True)