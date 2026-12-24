from twilio.rest import Client
from dotenv import load_dotenv
import os

load_dotenv()

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")

client = Client(account_sid, auth_token)


message = client.messages.create(
    from_="whatsapp:+14155238886",
    body="🌧️ Rain Alert Test Message from RainAlert App",
    to="whatsapp:+917409703777"
)


print("Message sent successfully!")
print(message.sid)