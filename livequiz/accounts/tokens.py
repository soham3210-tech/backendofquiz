from rest_framework_simplejwt.tokens import Token
from datetime import timedelta

class verifytoken(Token):
    token_type='email verifi token'
    lifetime=timedelta(minutes=5)

class resettoken(Token):
    token_type='reset pws'
    lifetime=timedelta(minutes=5)