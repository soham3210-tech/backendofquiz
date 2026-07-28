from django.urls import path
from . import consumer
url_routes=[
    path('quiz/<str:roomname>',consumer.Quizconsumer.as_asgi()),
]