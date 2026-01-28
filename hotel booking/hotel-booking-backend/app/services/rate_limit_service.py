from app.core.rate_limiter import rate_limiter
from fastapi import Request, Depends

async def check_rate_limit(request: Request):
    await rate_limiter(request)
