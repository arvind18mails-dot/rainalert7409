from services.air_quality_services import (
    get_coordinates,
    get_air_quality
)


city = "Mathura"

coordinates = get_coordinates(city)

if coordinates:

    lat, lon = coordinates

    print("Latitude:", lat)
    print("Longitude:", lon)

    data = get_air_quality(lat, lon)

    print("\nAir Quality Data:")
    print(data)

else:

    print("❌ Could not find city")