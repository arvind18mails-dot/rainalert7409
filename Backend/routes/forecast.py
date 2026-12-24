from flask import Blueprint, request, jsonify

from services.weather_service import get_forecast


forecast_bp = Blueprint(
    "forecast",
    __name__
)


@forecast_bp.route("/forecast")
def forecast():

    city = request.args.get("city")

    if not city:
        return jsonify({
            "error":"City required"
        })


    data = get_forecast(city)

    return jsonify(data)