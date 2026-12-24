from flask import Blueprint, request, jsonify
import json
import os

user_bp = Blueprint("users", __name__)


@user_bp.route("/save-user", methods=["POST"])
def save_user():

    try:
        # Get data from React
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "No data received"
            }), 400

        # Read users.json
        if os.path.exists("users.json"):

            with open("users.json", "r") as file:
                users = json.load(file)

        else:
            users = []

        # Create user data
        user = {
            "name": data.get("name", ""),
            "email": data.get("email", ""),
            "city": data.get("city", ""),

            # Alert preferences
            "rain": data.get("rain", False),
            "thunderstorm": data.get("thunderstorm", False),
            "airQuality": data.get("airQuality", False),
            "temperature": data.get("temperature", False),
            "humidity": data.get("humidity", False),
            "wind": data.get("wind", False)
        }

        # Add user
        users.append(user)

        # Save users
        with open("users.json", "w") as file:
            json.dump(users, file, indent=4)

        print("✅ User saved:", user)

        return jsonify({
            "message": "User saved successfully",
            "user": user
        }), 200

    except Exception as e:

        print("❌ Error saving user:", e)

        return jsonify({
            "error": str(e)
        }), 500