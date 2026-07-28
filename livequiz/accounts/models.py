from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    email=models.EmailField(unique=True)#by default the email was bank=true and not unique 
    USERNAME_FIELD='email'#this is to show in the login page 
    REQUIRED_FIELDS = ["username"]#this is for just asking in the  superuser 
    #by default there is this
    # USERNAME_FIELD='username'#both cannot be email
    # REQUIRED_FIELDS = ["email"] 
    def __str__(self):
        return self.username

