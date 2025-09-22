from typing import Any, Optional
import json
import hashlib
from datetime import datetime, timedelta
from functools import wraps

class SimpleCache:
    def __init__(self, ttl_seconds: int = 300):
        self.cache = {}
        self.ttl = ttl_seconds
        
    def _generate_key(self, *args, **kwargs) -> str:
        key_data = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True, default=str)
        return hashlib.md5(key_data.encode()).hexdigest()
        
    def get(self, key: str) -> Optional[Any]:
        if key in self.cache:
            data, timestamp = self.cache[key]
            if datetime.now() - timestamp < timedelta(seconds=self.ttl):
                return data
            else:
                del self.cache[key]  # Expired
        return None
        
    def set(self, key: str, value: Any):
        self.cache[key] = (value, datetime.now())
        
    def clear(self):
        self.cache.clear()
        
    def size(self) -> int:
        return len(self.cache)

# Global cache instances
driver_cache = SimpleCache(ttl_seconds=300)  # 5 minutes
fare_cache = SimpleCache(ttl_seconds=600)    # 10 minutes

def cached_driver_search(func):
    """Decorator to cache driver search results"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        cache_key = driver_cache._generate_key(*args, **kwargs)
        cached_result = driver_cache.get(cache_key)
        
        if cached_result:
            cached_result["_from_cache"] = True
            return cached_result
            
        result = await func(*args, **kwargs)
        driver_cache.set(cache_key, result)
        return result
    return wrapper
