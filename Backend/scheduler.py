import json
import os
import time
from datetime import datetime

import scheduler as scheduler

from services.weather_service import get_forecast
from services.air_quality_services import (
    get_coordinates,
    get_air_quality,
)
from email_service import send_email


# ==========================================================
# CONFIGURATION
# ==========================================================

USERS_FILE = "users.json"
ALERT_FILE = "sent_alerts.json"

# Keep the same alert thresholds as the original RainAlert code.
HIGH_TEMPERATURE_C = 40
HIGH_HUMIDITY_PERCENT = 85
HIGH_WIND_SPEED_MPS = 15


# ==========================================================
# TERMINAL DISPLAY HELPERS
# ==========================================================

def print_line(character="─", width=64):
    print(character * width)


def print_heading(title):
    print()
    print_line("═")
    print(title.center(64))
    print_line("═")


def print_section(title):
    print()
    print(f"{title}")
    print_line("─")


def preference_label(enabled):
    return "Enabled ✅" if enabled else "Disabled"


def display_value(value, decimals=1):
    """Format numeric API values without failing on unexpected values."""
    try:
        return f"{float(value):.{decimals}f}"
    except (TypeError, ValueError):
        return str(value)


def make_report_stats():
    return {
        "users_processed": 0,
        "alerts_detected": 0,
        "emails_sent": 0,
        "emails_failed": 0,
        "duplicate_skipped": 0,
    }


# ==========================================================
# ALERT FILE HELPERS
# ==========================================================

def create_alert_file():
    if not os.path.exists(ALERT_FILE):
        with open(ALERT_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, indent=4)


def read_saved_alerts():
    create_alert_file()

    try:
        with open(ALERT_FILE, "r", encoding="utf-8") as file:
            alerts = json.load(file)

        return alerts if isinstance(alerts, list) else []

    except (json.JSONDecodeError, FileNotFoundError):
        return []


def already_sent(email, city, alert_type):
    today = datetime.now().strftime("%Y-%m-%d")
    alerts = read_saved_alerts()

    for alert in alerts:
        if (
            alert.get("email") == email
            and alert.get("city") == city
            and alert.get("alert_type") == alert_type
            and alert.get("date") == today
        ):
            return True

    return False


def save_alert(email, city, alert_type):
    alerts = read_saved_alerts()
    today = datetime.now().strftime("%Y-%m-%d")

    alerts.append({
        "email": email,
        "city": city,
        "alert_type": alert_type,
        "date": today,
    })

    with open(ALERT_FILE, "w", encoding="utf-8") as file:
        json.dump(alerts, file, indent=4)


# ==========================================================
# SEND ALERT EMAIL
# ==========================================================

def send_alert(user, alert_type, subject, message, report_stats=None, html_body=None):
    """Send one alert, while preserving the once-per-day duplicate check."""
    email = user.get("email", "")
    city = user.get("city", "")
    readable_type = alert_type.replace("_", " ").title()

    if already_sent(email, city, alert_type):
        if report_stats is not None:
            report_stats["duplicate_skipped"] += 1

        print(
            f"↪ {readable_type}: A notification was already sent today. "
            "No duplicate email was sent."
        )
        return "duplicate"

    try:
        success = send_email(
    subject=subject,
    body=message,
    receiver=email,
    html_body=html_body,
)
        
    except Exception as error:
        success = False
        print(f"   Email service error: {error}")

    if success:
        save_alert(email, city, alert_type)

        if report_stats is not None:
            report_stats["emails_sent"] += 1

        print(f"📨 {readable_type}: Email notification sent successfully.")
        return "sent"

    if report_stats is not None:
        report_stats["emails_failed"] += 1

    print(f"⚠️ {readable_type}: Email could not be sent. Please check email settings.")
    return "failed"


# ==========================================================
# FRIENDLY WEATHER / AIR-QUALITY REPORTS
# ==========================================================

def print_user_profile(user, preferences):
    name = user.get("name") or "RainAlert user"
    email = user.get("email") or "Not provided"
    city = user.get("city") or "Unknown city"

    print_heading("🌦️ RAINALERT - PERSONAL WEATHER REPORT")
    print(f"👤 Registered user : {name}")
    print(f"📧 Email address   : {email}")
    print(f"📍 Selected city   : {city.title() if isinstance(city, str) else city}")

    print_section("📋 YOUR ALERT PREFERENCES")
    preference_rows = [
        ("🌧️ Rain alerts", preferences["rain"]),
        ("⛈️ Thunderstorm alerts", preferences["thunderstorm"]),
        ("🌍 Air-quality alerts", preferences["air_quality"]),
        ("🌡️ High-temperature alerts", preferences["temperature"]),
        ("💧 High-humidity alerts", preferences["humidity"]),
        ("💨 Strong-wind alerts", preferences["wind"]),
    ]

    for label, enabled in preference_rows:
        print(f"{label:<30} {preference_label(enabled)}")

    print_line()
    print("🔎 Checking the latest available forecast and air-quality data...")


def print_aqi_report(aqi, pm25, pm10, city):
    aqi_details = {
        1: (
            "Good",
            "Air quality is good. Normal outdoor activities are generally suitable.",
            "No special precautions are normally needed.",
        ),
        2: (
            "Fair",
            "Air quality is acceptable for most people.",
            "People who are unusually sensitive to air pollution should pay attention to symptoms.",
        ),
        3: (
            "Moderate",
            "Some sensitive people may be affected by air pollution.",
            "Sensitive individuals should consider reducing prolonged or strenuous outdoor activity if they feel unwell.",
        ),
        4: (
            "Poor",
            "Air pollution is high and may affect health, especially for sensitive groups.",
            "Reduce prolonged outdoor activity. Sensitive people should take extra care.",
        ),
        5: (
            "Very Poor",
            "Air pollution is very high and may affect health.",
            "Limit outdoor exposure where possible and follow local health guidance.",
        ),
    }

    details = aqi_details.get(aqi)
    if details is None:
        print("⚠️ Air-quality index received an unrecognised value.")
        return None

    quality, meaning, advice = details

    print_section(f"🌍 AIR-QUALITY REPORT - {city.title()}")
    print(f"Air-quality category : {quality}")
    print(f"Air Quality Index    : {aqi} out of 5")
    print(f"PM2.5 (fine particles) : {display_value(pm25, 2)} µg/m³")
    print(f"PM10 (particles)       : {display_value(pm10, 2)} µg/m³")
    print()
    print("What this means:")
    print(meaning)
    print()
    print("Suggested precaution:")
    print(advice)
    print_line()

    return quality


# ==========================================================
# MAIN WEATHER CHECK
# ==========================================================

def check_weather():
    started_at = datetime.now()
    report_stats = make_report_stats()

    print_heading("🌦️ RAINALERT WEATHER MONITORING")
    print(f"🕒 Report generated : {started_at.strftime('%d %B %Y, %I:%M:%S %p')}")
    print("📡 Monitoring saved user preferences and local conditions...")

    # Read registered users first.
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as file:
            users = json.load(file)
    except FileNotFoundError:
        print(f"\n⚠️ User data file '{USERS_FILE}' was not found.")
        print("   No registered users could be checked.")
        return
    except json.JSONDecodeError:
        print(f"\n⚠️ The '{USERS_FILE}' file contains invalid JSON.")
        print("   Please check the file format before running the scheduler again.")
        return

    if not isinstance(users, list) or not users:
        print("\nℹ️ No registered users were found. Nothing to check.")
        return

    print(f"\n👥 Registered users found: {len(users)}")

    for user_number, user in enumerate(users, start=1):
        if not isinstance(user, dict):
            print(f"\n⚠️ User record #{user_number} is not valid and was skipped.")
            continue

        name = user.get("name") or "RainAlert user"
        email = user.get("email", "")
        city = user.get("city", "")

        preferences = {
            "rain": bool(user.get("rain", False)),
            "thunderstorm": bool(user.get("thunderstorm", False)),
            "air_quality": bool(user.get("airQuality", False)),
            "temperature": bool(user.get("temperature", False)),
            "humidity": bool(user.get("humidity", False)),
            "wind": bool(user.get("wind", False)),
        }

        print_user_profile(user, preferences)

        if not city:
            print("⚠️ No city is saved for this user. This user was skipped.")
            print_line()
            continue

        try:
            # ----------------------------------------------
            # GET WEATHER FORECAST
            # ----------------------------------------------
            forecast = get_forecast(city)

            if not forecast or not isinstance(forecast, dict):
                print(f"⚠️ Weather data is currently unavailable for {city.title()}.")
                print("   Please check the weather API connection and try again later.")
                print_line()
                continue

            forecast_items = forecast.get("list")
            if not isinstance(forecast_items, list) or not forecast_items:
                print(f"⚠️ No forecast details were returned for {city.title()}.")
                print_line()
                continue

            report_stats["users_processed"] += 1
            print_section(f"🌤️ WEATHER CHECK - {city.title()}")

            # ----------------------------------------------
            # RAIN ALERT
            # ----------------------------------------------
            if preferences["rain"]:
                rain_match = None

                for item in forecast_items:
                    weather_entries = item.get("weather") or []
                    weather_main = weather_entries[0].get("main", "") if weather_entries else ""

                    if weather_main in ("Rain", "Drizzle"):
                        rain_match = (item, weather_main)
                        break

                if rain_match:
                    item, weather_main = rain_match
                    report_stats["alerts_detected"] += 1
                    rain_time = item.get("dt_txt", "Forecast time unavailable")
                    main_data = item.get("main", {})
                    temperature = main_data.get("temp", "N/A")
                    humidity = main_data.get("humidity", "N/A")

                    print(f"🌧️ Rain is expected in {city.title()}.")
                    print(f"   Expected time : {rain_time}")
                    print(f"   Conditions    : {weather_main}")
                    print("   Recommendation: Carry an umbrella.")

                    message = f"""🌧️ RAIN ALERT

Hello {name},

Rain is expected in {city.title()}.

Expected time:
{rain_time}

Weather condition:
{weather_main}

Temperature:
{temperature}°C

Humidity:
{humidity}%

Please carry an umbrella and plan your travel accordingly.

Regards,
RainAlert System
"""
                    send_alert(
                        user,
                        "rain",
                        "🌧️ Rain Alert",
                        message,
                        report_stats,
                    )
                else:
                    print(f"✅ Rain update: No rain is expected in the available forecast for {city.title()}.")
            else:
                print("⏭️ Rain alerts are disabled in this user's preferences.")

            # ----------------------------------------------
            # THUNDERSTORM ALERT
            # ----------------------------------------------
            if preferences["thunderstorm"]:
                storm_match = None

                for item in forecast_items:
                    weather_entries = item.get("weather") or []
                    weather_main = weather_entries[0].get("main", "") if weather_entries else ""

                    if weather_main == "Thunderstorm":
                        storm_match = item
                        break

                if storm_match:
                    report_stats["alerts_detected"] += 1
                    storm_time = storm_match.get("dt_txt", "Forecast time unavailable")

                    print(f"⛈️ A thunderstorm is expected in {city.title()}.")
                    print(f"   Expected time : {storm_time}")
                    print("   Recommendation: Stay indoors and avoid unnecessary travel.")

                    message = f"""⛈️ THUNDERSTORM ALERT

Hello {name},

A thunderstorm is expected in {city.title()}.

Expected time:
{storm_time}

Please stay indoors, keep away from exposed areas, and avoid unnecessary travel.

Regards,
RainAlert System
"""
                    send_alert(
                        user,
                        "thunderstorm",
                        "⛈️ Thunderstorm Alert",
                        message,
                        report_stats,
                    )
                else:
                    print(f"✅ Storm update: No thunderstorm is expected in the available forecast for {city.title()}.")
            else:
                print("⏭️ Thunderstorm alerts are disabled in this user's preferences.")

            # ----------------------------------------------
            # TEMPERATURE ALERT
            # ----------------------------------------------
            if preferences["temperature"]:
                temperature_match = None

                for item in forecast_items:
                    main_data = item.get("main", {})
                    temperature = main_data.get("temp")

                    try:
                        is_high_temperature = float(temperature) >= HIGH_TEMPERATURE_C
                    except (TypeError, ValueError):
                        is_high_temperature = False

                    if is_high_temperature:
                        temperature_match = (item, float(temperature))
                        break

                if temperature_match:
                    item, temperature = temperature_match
                    report_stats["alerts_detected"] += 1
                    temp_time = item.get("dt_txt", "Forecast time unavailable")

                    print(f"🌡️ High temperature is expected in {city.title()}.")
                    print(f"   Expected temperature : {temperature:.1f}°C")
                    print(f"   Expected time        : {temp_time}")

                    message = f"""🌡️ HIGH TEMPERATURE ALERT

Hello {name},

A high temperature is expected in {city.title()}.

Expected temperature:
{temperature:.1f}°C

Expected time:
{temp_time}

Stay hydrated, seek shade, and avoid unnecessary outdoor activity during the hottest part of the day.

Regards,
RainAlert System
"""
                    send_alert(
                        user,
                        "temperature",
                        "🌡️ High Temperature Alert",
                        message,
                        report_stats,
                    )
                else:
                    print(f"✅ Temperature update: No forecast temperature of {HIGH_TEMPERATURE_C}°C or higher was found.")
            else:
                print("⏭️ Temperature alerts are disabled in this user's preferences.")

            # ----------------------------------------------
            # HUMIDITY ALERT
            # ----------------------------------------------
            if preferences["humidity"]:
                humidity_match = None

                for item in forecast_items:
                    humidity = item.get("main", {}).get("humidity")

                    try:
                        is_high_humidity = float(humidity) >= HIGH_HUMIDITY_PERCENT
                    except (TypeError, ValueError):
                        is_high_humidity = False

                    if is_high_humidity:
                        humidity_match = (item, float(humidity))
                        break

                if humidity_match:
                    item, humidity = humidity_match
                    report_stats["alerts_detected"] += 1
                    humidity_time = item.get("dt_txt", "Forecast time unavailable")

                    print(f"💧 High humidity is expected in {city.title()}.")
                    print(f"   Expected humidity : {humidity:.0f}%")
                    print(f"   Expected time     : {humidity_time}")

                    message = f"""💧 HIGH HUMIDITY ALERT

Hello {name},

High humidity is expected in {city.title()}.

Expected humidity:
{humidity:.0f}%

Expected time:
{humidity_time}

Drink water regularly and take breaks in a cool, comfortable place.

Regards,
RainAlert System
"""
                    send_alert(
                        user,
                        "humidity",
                        "💧 High Humidity Alert",
                        message,
                        report_stats,
                    )
                else:
                    print(f"✅ Humidity update: No forecast humidity of {HIGH_HUMIDITY_PERCENT}% or higher was found.")
            else:
                print("⏭️ Humidity alerts are disabled in this user's preferences.")

            # ----------------------------------------------
            # WIND ALERT
            # ----------------------------------------------
            if preferences["wind"]:
                wind_match = None

                for item in forecast_items:
                    wind_speed = item.get("wind", {}).get("speed")

                    try:
                        is_high_wind = float(wind_speed) >= HIGH_WIND_SPEED_MPS
                    except (TypeError, ValueError):
                        is_high_wind = False

                    if is_high_wind:
                        wind_match = (item, float(wind_speed))
                        break

                if wind_match:
                    item, wind_speed_mps = wind_match
                    report_stats["alerts_detected"] += 1
                    wind_kmh = wind_speed_mps * 3.6
                    wind_time = item.get("dt_txt", "Forecast time unavailable")

                    print(f"💨 Strong winds are expected in {city.title()}.")
                    print(f"   Expected wind speed : {wind_kmh:.1f} km/h")
                    print(f"   Expected time       : {wind_time}")

                    message = f"""💨 HIGH WIND ALERT

Hello {name},

Strong winds are expected in {city.title()}.

Expected wind speed:
{wind_kmh:.1f} km/h

Expected time:
{wind_time}

Be careful outdoors and secure loose objects where possible.

Regards,
RainAlert System
"""
                    send_alert(
                        user,
                        "wind",
                        "💨 High Wind Alert",
                        message,
                        report_stats,
                    )
                else:
                    print(f"✅ Wind update: No forecast wind speed of {HIGH_WIND_SPEED_MPS} m/s or higher was found.")
            else:
                print("⏭️ Wind alerts are disabled in this user's preferences.")

            # ----------------------------------------------
            # AIR-QUALITY ALERT
            # ----------------------------------------------
            if preferences["air_quality"]:
                print_section("🌍 CHECKING AIR QUALITY")

                coordinates = get_coordinates(city)

                if not coordinates:
                    print(f"⚠️ Could not find location coordinates for {city.title()}.")
                else:
                    lat, lon = coordinates
                    air_data = get_air_quality(lat, lon)
                    air_list = air_data.get("list", []) if isinstance(air_data, dict) else []

                    if not air_list:
                        print("⚠️ Air-quality information is currently unavailable.")
                    else:
                        air_info = air_list[0]
                        main_info = air_info.get("main", {})
                        components = air_info.get("components", {})

                        try:
                            aqi = int(main_info.get("aqi"))
                        except (TypeError, ValueError):
                            aqi = None

                        pm25 = components.get("pm2_5", "N/A")
                        pm10 = components.get("pm10", "N/A")

                        quality = print_aqi_report(aqi, pm25, pm10, city) if aqi is not None else None

                        if aqi is None:
                            print("⚠️ The air-quality service returned an invalid AQI value.")
                        elif aqi >= 4:
                            report_stats["alerts_detected"] += 1

                            message = f"""🌍 AIR QUALITY ALERT

Hello {name},

The air quality in {city.title()} is currently rated as {quality}.

Air Quality Index:
{aqi} out of 5

PM2.5 (fine particles):
{pm25} µg/m³

PM10 (particles):
{pm10} µg/m³

Air pollution is high. Limit prolonged outdoor exposure where possible and follow local health guidance.

Regards,
RainAlert System
"""
                            send_alert(
                                user,
                                "airQuality",
                                f"🌍 {quality} Air Quality Alert",
                                message,
                                report_stats,
                            )
                        else:
                            print("✅ No high-level air-quality email alert is needed at this time.")
            else:
                print("⏭️ Air-quality alerts are disabled in this user's preferences.")

        except Exception as error:
            # A problem with one user's data/API response should not stop other users.
            print(f"\n⚠️ Could not complete the report for {name} ({city}).")
            print(f"   Details: {error}")

        finally:
            print_line("─")

    # ----------------------------------------------
    # FINAL RUN SUMMARY
    # ----------------------------------------------
    finished_at = datetime.now()
    duration = (finished_at - started_at).total_seconds()

    print_heading("📊 RAINALERT RUN SUMMARY")
    print(f"👥 Registered users       : {len(users)}")
    print(f"✅ Users checked          : {report_stats['users_processed']}")
    print(f"🔔 Weather/air alerts found: {report_stats['alerts_detected']}")
    print(f"📨 Emails sent             : {report_stats['emails_sent']}")
    print(f"↪ Duplicate emails skipped: {report_stats['duplicate_skipped']}")
    print(f"⚠️ Emails not sent         : {report_stats['emails_failed']}")
    print(f"⏱️ Check duration          : {duration:.1f} seconds")
    print(f"🕒 Finished at             : {finished_at.strftime('%d %B %Y, %I:%M:%S %p')}")
    print_line("═")
    print("✅ Weather monitoring cycle completed. Thank you for using RainAlert!")
    print_line("═")


# ==========================================================
# BACKWARD-COMPATIBLE FUNCTION NAME
# ==========================================================

def check_rain():
    check_weather()


# ==========================================================
# OPTIONAL STANDALONE SCHEDULER
# ==========================================================

if __name__ == "__main__":
    print_heading("🌦️ RAINALERT SCHEDULER STARTED")
    print("The first weather check will run now.")
    check_weather()

    # Check every hour, matching the original schedule.
    scheduler.every(1).hours.do(check_weather)
    print("\n⏰ Next automatic check: in 1 hour.")

    try:
        while True:
            scheduler.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n🛑 RainAlert scheduler stopped by user.")
