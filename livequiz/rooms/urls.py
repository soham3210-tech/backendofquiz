from django.urls import path
from .views import roomsviews,joinroomviews,startroomviews

urlpatterns = [
    path('room/create',roomsviews.as_view()),
    path('room/join',joinroomviews.as_view()),
    path('room/start',startroomviews.as_view()),
]