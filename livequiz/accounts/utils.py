from django.core.mail import send_mail
from django.template.loader import render_to_string
from .tokens import verifytoken,resettoken
from datetime import timedelta
from .models import User

def mail_verification(user):
    token=verifytoken()
    token['user_id']=user.id
    token['purpose']='email verification'
    valid_token=str(token)
    verification_link=f"http://localhost:8000/verify_email/{valid_token}"
    send_mail(
        subject='do verify the mail ',
        message=f'''look the down below 
        
        this is the verification link given below :

        {verification_link}
        
        ''',
        from_email=None,
        recipient_list=[user.email]
    )


def resetpwsmail(data):
    token=resettoken()
    user=User.objects.filter(email=data).first()
    token['user_id']=user.id
    token['purpose']='reset pws'
    valid_token=str(token)
    verification_link=f"http://localhost:8000/resetpws/{valid_token}"
    send_mail(
        subject=' reset the pws  ',
        message=f'''look do click the link down below to change the pws 
        
        this is the pws reset  link given below :

        {verification_link}
        
        ''',
        from_email=None,
        recipient_list=[data]
    )
