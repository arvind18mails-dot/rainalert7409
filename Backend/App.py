from flask import Flask
from flask_cors import CORS
from routes.weather import weather_bp
from routes.forecast import forecast_bp
from routes.users import user_bp
from services.scheduler_service import start_scheduler



app = Flask(__name__)

CORS(app)


app.register_blueprint(weather_bp)

app.register_blueprint(forecast_bp)

app.register_blueprint(user_bp)



# Start background scheduler

start_scheduler()



@app.route("/")
def home():

    return {
        "message":"RainAlert Backend Running"
    }



if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )