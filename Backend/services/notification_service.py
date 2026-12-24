from twilio.rest import Client
from dotenv import load_dotenv
import os


load_dotenv()


client = Client(
    os.getenv("TWILIO_ACCOUNT_SID"),
    os.getenv("TWILIO_AUTH_TOKEN")
)



def send_whatsapp_alert(phone, message):


    msg = client.messages.create(

        from_=os.getenv("TWILIO_WHATSAPP_NUMBER"),

        body=message,

        to=f"whatsapp:{phone}"

    )


    print("WhatsApp Message SID:", msg.sid)


    return msg.sid