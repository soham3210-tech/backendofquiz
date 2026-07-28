from django.contrib import admin


from .models import Room,players

class roomadmin(admin.ModelAdmin):
    list_display=['name','code','host','status']

class playeradmin(admin.ModelAdmin):
    list_display=['room','user','role','score']

admin.site.register(Room,roomadmin)
admin.site.register(players,playeradmin)