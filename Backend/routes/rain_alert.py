from flask import Blueprint, request, jsonify

from services.weather_service import get_forecast


rain_alert_bp = Blueprint(
    "rain_alert",
    __name__
)



@rain_alert_bp.route("/rain-alert")
def rain_alert():

    city = request.args.get("city")


    if not city:

        return jsonify({
            "error":"City name required"
        })


    forecast = get_forecast(city)


    rain_conditions = [
        "Rain",
        "Drizzle",
        "Thunderstorm"
    ]


    for item in forecast["list"]:

        weather = item["weather"][0]["main"]


        if weather in rain_conditions:


            return jsonify({

                "rain": True,

                "time": item["dt_txt"],

                "weather": weather,

                "message":"Carry Umbrella ☔"

            })


    return jsonify({

        "rain": False,

        "message":"No rain expected in next few hours ☀️"

    })