import aiohttp
import json
import redis.asyncio as redis
from app.config import OPENWEATHER_API_KEY, WEATHERAPI_KEY, REDIS_HOST, REDIS_PORT

BASE_OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
BASE_WEATHERAPI_URL = "http://api.weatherapi.com/v1/current.json"


async def get_openweather(city: str):
    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric"
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(BASE_OPENWEATHER_URL, params=params) as resp:
            data = await resp.json()
            return {
                "source": "OpenWeather",
                "temp": data["main"]["temp"],
                "humidity": data["main"]["humidity"]
            }


async def get_weatherapi(city: str):
    params = {
        "key": WEATHERAPI_KEY,
        "q": city
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(BASE_WEATHERAPI_URL, params=params) as resp:
            data = await resp.json()
            return {
                "source": "WeatherAPI",
                "temp": data["current"]["temp_c"],
                "humidity": data["current"]["humidity"]
            }


async def get_weather_data(city: str):
    """Fetches data from both APIs and returns a combined list with Redis caching."""
    redis_client = redis.from_url(f"redis://{REDIS_HOST}:{REDIS_PORT}", decode_responses=True)

    cache_key = f"weather:{city.lower()}"

    # Check cache first
    cached_data = await redis_client.get(cache_key)
    if cached_data:
        print("Cache hit!")
        return json.loads(cached_data)

    print("Cache miss! Fetching from APIs...")
    ow_data = await get_openweather(city)
    wa_data = await get_weatherapi(city)

    result = [ow_data, wa_data]

    # Store in cache for 10 minutes (600 seconds)
    await redis_client.set(cache_key, json.dumps(result), ex=600)

    return result
