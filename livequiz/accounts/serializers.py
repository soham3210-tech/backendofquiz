from .models import User
from rest_framework import serializers
from .utils import mail_verification
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class signupserializer(serializers.ModelSerializer):
    password1=serializers.CharField(write_only=True)
    password2=serializers.CharField(write_only=True)
   
    class Meta:
        model=User
        fields=['username','email','password1','password2']


    def validate(self,attrs):
        if attrs['password1']!=attrs['password2']:
            raise serializers.ValidationError('the passwords didnot get matched')
        return attrs
        
    def validate_username(self,value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('the username exists already')
        return value
    
    def validate_email(self,value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('the email exists already')
        return value

    def create(self,validated_data):
        user=User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password1'],
            is_active=False
        )
        return user

class loginviewserializer(TokenObtainPairSerializer):

    def validate(self, attrs):
        user=User.objects.filter(email=attrs['email']).first()
        if user is None:
            raise serializers.ValidationError('user not found ')
        if user.is_active==False:
            mail_verification(user)
            raise serializers.ValidationError('mail_sent')
        return super().validate(attrs) 

class resetpwstokenserializer(serializers.ModelSerializer):
    password1=serializers.CharField(write_only=True)
    password2=serializers.CharField(write_only=True)
    class Meta:
        model=User
        fields=['password1','password2']

    def validate(self,attrs):
        if attrs['password1']!=attrs['password2']:
            raise serializers.ValidationError('the passwords didnot get matched')
        return attrs
    
    def update(self,instance,validated_data):
        instance.set_password(validated_data['password1'])
        instance.save()
        return instance
        
class resetpwsviewserializer(serializers.ModelSerializer):
    email=serializers.EmailField()
    class Meta:
        model=User
        fields=['email']

    def validate_email(self,value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError('no such user found')
        return value
