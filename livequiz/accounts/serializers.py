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
            is_active=True
        )
        return user

class loginviewserializer(TokenObtainPairSerializer):
    username = serializers.CharField(required=False, write_only=True)
    email = serializers.EmailField(required=True, write_only=True)

    def validate(self, attrs):
        # Get email and password from the request
        email = attrs.get('email')
        password = attrs.get('password')

        # Find user by email
        user = User.objects.filter(email=email).first()
        if user is None:
            raise serializers.ValidationError({'email': 'user not found'})

        # Manually authenticate with email instead of username
        from django.contrib.auth import authenticate
        authenticated_user = authenticate(username=email, password=password)

        if authenticated_user is None:
            raise serializers.ValidationError({'email': 'Invalid credentials'})

        # Create tokens manually
        from rest_framework_simplejwt.tokens import RefreshToken
        refresh = RefreshToken.for_user(authenticated_user)

        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        } 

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
