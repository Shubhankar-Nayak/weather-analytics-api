import httpx
from app.config import WEATHERAPI_KEY

BASE_URL = "http://api.weatherapi.com/v1/current.json"

async def get_weatherapi(city: str):
    try:
        async with httpx.AsyncClient() as client:
            params = {
                "key": WEATHERAPI_KEY,
                "q": city,
                "aqi": "no"
            }
            response = await client.get(BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()

            return {
                "source": "WeatherAPI",
                "temp": data["current"]["temp_c"],
                "humidity": data["current"]["humidity"]
            }
    except Exception as e:
        raise RuntimeError(f"WeatherAPI error: {str(e)}")
