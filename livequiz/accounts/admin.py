from django.contrib import admin
from .models import User
from django.contrib.auth.admin import UserAdmin

class adminuser(UserAdmin):
    list_display = UserAdmin.list_display + ('is_active',)

admin.site.register(User,adminuser)