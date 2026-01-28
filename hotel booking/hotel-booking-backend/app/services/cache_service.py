import json
import hashlib
from typing import Optional, Dict, Any
from app.db.redis_client import get_redis_client

class CacheService:
    def __init__(self):
        self.redis_client = None
    
    async def _get_redis(self):
        """Get Redis client lazily"""
        if self.redis_client is None:
            self.redis_client = await get_redis_client()
        return self.redis_client
    
    def generate_cache_key(self, prefix: str = "search", **params) -> str:
        """
        Generate a unique cache key based on search parameters.
        Uses MD5 hash of sorted parameters to ensure consistency.
        """
        # Sort parameters to ensure consistent key generation
        sorted_params = sorted(params.items())
        params_str = json.dumps(sorted_params, default=str)
        hash_value = hashlib.md5(params_str.encode()).hexdigest()
        return f"{prefix}:{hash_value}"
    
    async def get_search_results(self, cache_key: str) -> Optional[Dict]:
        """
        Retrieve cached search results from Redis.
        Returns None if key doesn't exist or Redis is unavailable.
        """
        try:
            redis = await self._get_redis()
            if redis is None:
                return None
            
            cached_data = await redis.get(cache_key)
            if cached_data:
                return json.loads(cached_data)
            return None
        except Exception as e:
            # Log error but don't fail - gracefully degrade
            print(f"Cache get error: {e}")
            return None
    
    async def set_search_results(
        self,
        cache_key: str,
        data: Dict,
        ttl: int = 300  # 5 minutes default
    ) -> None:
        """
        Store search results in Redis with TTL.
        Fails gracefully if Redis is unavailable.
        """
        try:
            redis = await self._get_redis()
            if redis is None:
                return
            
            serialized_data = json.dumps(data, default=str)
            await redis.setex(cache_key, ttl, serialized_data)
        except Exception as e:
            # Log error but don't fail - gracefully degrade
            print(f"Cache set error: {e}")
    
    async def invalidate_hotel_cache(self, hotel_id: str) -> None:
        """
        Invalidate all cache entries related to a specific hotel.
        Uses pattern matching to find and delete related keys.
        """
        try:
            redis = await self._get_redis()
            if redis is None:
                return
            
            # Find all search cache keys (they start with "search:")
            pattern = "search:*"
            cursor = 0
            
            while True:
                cursor, keys = await redis.scan(cursor, match=pattern, count=100)
                
                # Delete keys in batch
                if keys:
                    await redis.delete(*keys)
                
                if cursor == 0:
                    break
                    
        except Exception as e:
            # Log error but don't fail
            print(f"Cache invalidation error: {e}")
    
    async def clear_all_cache(self) -> None:
        """Clear all cache entries. Use with caution."""
        try:
            redis = await self._get_redis()
            if redis is None:
                return
            
            await redis.flushdb()
        except Exception as e:
            print(f"Cache clear error: {e}")

# Singleton instance
cache_service = CacheService()
