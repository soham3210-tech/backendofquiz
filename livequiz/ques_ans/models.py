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
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.category

class Questions(models.Model):
    quiz=models.ForeignKey(Quiz,on_delete=models.CASCADE)
    random=models.CharField(default=random_num)
    question=models.TextField(max_length=100)
    image=models.ImageField(upload_to='photos/',blank=True,null=True)

    def __str__(self):
        return self.question

class Choices(models.Model):
    question=models.ForeignKey(Questions,on_delete=models.CASCADE,related_name='choices')
    choice=models.CharField(max_length=50)
    is_correct=models.BooleanField(default=False)