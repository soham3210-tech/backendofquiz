from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import signupview,loginview,verifyemail,resetpwsview,resetpwstokenview,DashboardStatsView

urlpatterns = [
    path('accounts/login',loginview.as_view()),
    path('accounts/token/refresh',TokenRefreshView.as_view()),
    path('accounts/signup',signupview.as_view()),
    path('verify_email/<str:token>',verifyemail.as_view()),
    path('accounts/resetpws',resetpwsview.as_view()),
    path('resetpws/<str:token>',resetpwstokenview.as_view()),
    path('accounts/dashboard/stats', DashboardStatsView.as_view()),
]