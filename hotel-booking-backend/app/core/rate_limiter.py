import redis.asyncio as redis
from fastapi import Request, HTTPException
from app.core.config import settings

redis_client = redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)

async def rate_limiter(request: Request, limit: int = 10, window: int = 60):
    client_ip = request.client.host
    key = f"rate_limit:{client_ip}"
    
    current = await redis_client.incr(key)
    if current == 1:
        await redis_client.expire(key, window)
    
    if current > limit:
        raise HTTPException(status_code=429, detail="Too Many Requests")
