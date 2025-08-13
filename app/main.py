from fastapi import FastAPI, HTTPException, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
import redis.asyncio as redis
from app.services.weather import get_weather_data
from app.config import REDIS_HOST, REDIS_PORT

# Initialize FastAPI app
app = FastAPI(title="Weather Analytics API", version="1.0.0")

# Redis client
redis_client = redis.from_url(f"redis://{REDIS_HOST}:{REDIS_PORT}", decode_responses=True)

# Rate limiter
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/")
async def root():
    return {"message": "Weather Analytics API is running"}

@app.get("/weather/{city}")
@limiter.limit("5/minute")
async def weather(request: Request, city: str):
    try:
        data = await get_weather_data(city)
        return {"city": city, "sources": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Optional: health check endpoint
@app.get("/health")
async def health():
    try:
        pong = await redis_client.ping()
        return {"status": "ok", "redis": pong}
    except Exception as e:
        return {"status": "error", "error": str(e)}
