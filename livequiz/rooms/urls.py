from django.urls import path
from .views import roomsviews,joinroomviews,startroomviews,endroomviews,leaveroomview

urlpatterns = [
    path('room/create',roomsviews.as_view()),
    path('room/join',joinroomviews.as_view()),
    path('room/start',startroomviews.as_view()),
    path('room/end',endroomviews.as_view()),
    path('room/leave',leaveroomview.as_view()),
    
]