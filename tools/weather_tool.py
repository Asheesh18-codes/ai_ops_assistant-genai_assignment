import requests
import os
from dotenv import load_dotenv

load_dotenv()

def get_weather(city: str) -> dict:
    """
    Get current weather for a city using OpenWeatherMap API.
    Returns structured JSON with weather details.
    """
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return {"error": "Missing OPENWEATHER_API_KEY configuration"}
        
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": api_key,
        "units": "metric" # Celsius
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 404:
            return {"error": f"City '{city}' not found."}
            
        response.raise_for_status()
        data = response.json()
        
        weather_info = {
            "city": data.get("name"),
            "temperature": data.get("main", {}).get("temp"),
            "condition": data.get("weather", [{}])[0].get("description"),
            "unit": "Celsius"
        }
        
        return weather_info
        
    except requests.exceptions.RequestException as e:
        return {"error": f"Weather API request failed: {str(e)}"}
