
import requests


def get_coordinates(city):
    response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        },
        timeout=15
    )
    response.raise_for_status()

    results = response.json().get("results", [])
    if not results:
        return None

    place = results[0]

    return {
        "name": place["name"],
        "country": place.get("country", "Unknown"),
        "latitude": place["latitude"],
        "longitude": place["longitude"]
    }


def get_weather_description(code):
    descriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        56: "Freezing drizzle",
        57: "Dense freezing drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        66: "Freezing rain",
        67: "Heavy freezing rain",
        71: "Slight snowfall",
        73: "Moderate snowfall",
        75: "Heavy snowfall",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail"
    }

    return descriptions.get(code, "Unknown condition")


def get_weather(city):
    location = get_coordinates(city)

    if not location:
        return {"error": f"Location not found: {city}"}

    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": (
                "temperature_2m,"
                "relative_humidity_2m,"
                "apparent_temperature,"
                "is_day,"
                "precipitation,"
                "rain,"
                "showers,"
                "snowfall,"
                "weather_code,"
                "cloud_cover,"
                "pressure_msl,"
                "surface_pressure,"
                "wind_speed_10m,"
                "wind_direction_10m,"
                "wind_gusts_10m"
            ),
            "timezone": "auto"
        },
        timeout=20
    )

    response.raise_for_status()

    data = response.json()
    current = data["current"]
    units = data["current_units"]

    return {
        "location": location["name"],
        "country": location["country"],
        "time": current["time"],
        "timezone": data.get("timezone", "Unknown"),
        "condition": get_weather_description(current["weather_code"]),
        "is_day": current["is_day"],
        "temperature": current["temperature_2m"],
        "temperature_unit": units["temperature_2m"],
        "feels_like": current["apparent_temperature"],
        "humidity": current["relative_humidity_2m"],
        "precipitation": current["precipitation"],
        "rain": current["rain"],
        "showers": current["showers"],
        "snowfall": current["snowfall"],
        "cloud_cover": current["cloud_cover"],
        "pressure": current["pressure_msl"],
        "surface_pressure": current["surface_pressure"],
        "wind_speed": current["wind_speed_10m"],
        "wind_speed_unit": units["wind_speed_10m"],
        "wind_direction": current["wind_direction_10m"],
        "wind_gusts": current["wind_gusts_10m"]
    }


if __name__ == "__main__":
    print(get_weather("Tokyo"))
