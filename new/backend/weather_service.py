import requests
import os
from functools import lru_cache

# Using Free GeoCoding + OpenMeteo (No key needed) as backup if OpenWeather key missing?
# Prompt says "OpenWeather API (context only)".
# I'll stick to OpenWeather but handle errors gracefully.

@lru_cache(maxsize=10)
def get_weather(city: str):
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return None

    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        response = requests.get(url, timeout=3)
        if response.status_code == 200:
            data = response.json()
            return {
                "temp": data["main"]["temp"],
                "condition": data["weather"][0]["main"],
                "description": data["weather"][0]["description"],
                "humidity": data["main"]["humidity"]
            }
    except Exception as e:
        print(f"Weather Error: {e}")
        
    return None # Explicit failure instead of mock
