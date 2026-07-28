from django.contrib import admin

from .models import Quiz,Choices,Questions

class quizadmin(admin.ModelAdmin):
    list_display=['id','category']

class choicesadmin(admin.ModelAdmin):
    list_display=['id','choice','question','is_correct']

class questionadmin(admin.ModelAdmin):
    list_display=['id','question','quiz']

admin.site.register(Quiz,quizadmin)
admin.site.register(Choices,choicesadmin)
admin.site.register(Questions,questionadmin)