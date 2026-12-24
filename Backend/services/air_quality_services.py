import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")


def get_coordinates(city):

    url = "https://api.openweathermap.org/geo/1.0/direct"

    params = {
        "q": city,
        "limit": 1,
        "appid": API_KEY
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        if not data:
            print(f"❌ Location not found: {city}")
            return None

        latitude = data[0]["lat"]
        longitude = data[0]["lon"]

        return latitude, longitude

    except requests.exceptions.RequestException as e:

        print("❌ Geocoding API Error:", e)

        return None


def get_air_quality(lat, lon):

    url = "https://api.openweathermap.org/data/2.5/air_pollution"

    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as e:

        print("❌ Air Quality API Error:", e)

        return None