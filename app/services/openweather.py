import httpx
from app.config import OPENWEATHER_API_KEY

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

async def get_openweather(city: str):
    try:
        async with httpx.AsyncClient() as client:
            params = {
                "q": city,
                "appid": OPENWEATHER_API_KEY,
                "units": "metric"
            }
            response = await client.get(BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()

            return {
                "source": "OpenWeather",
                "temp": data["main"]["temp"],
                "humidity": data["main"]["humidity"]
            }
    except Exception as e:
        raise RuntimeError(f"OpenWeather error: {str(e)}")
