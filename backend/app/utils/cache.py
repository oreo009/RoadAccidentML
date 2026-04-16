"""
Caching utilities with in-memory and optional Redis support
"""

import json
import hashlib
from typing import Any, Optional, Callable
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class CacheManager:
    """In-memory cache manager with TTL support"""
    
    def __init__(self, ttl_seconds: int = 300):
        self.cache = {}
        self.ttl_seconds = ttl_seconds
    
    def _generate_key(self, prefix: str, data: dict) -> str:
        """Generate cache key from data"""
        key_str = json.dumps(data, sort_keys=True)
        key_hash = hashlib.md5(key_str.encode()).hexdigest()
        return f"{prefix}:{key_hash}"
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key in self.cache:
            value, expiry = self.cache[key]
            if datetime.utcnow() < expiry:
                return value
            else:
                del self.cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None):
        """Set value in cache"""
        ttl = ttl_seconds or self.ttl_seconds
        expiry = datetime.utcnow() + timedelta(seconds=ttl)
        self.cache[key] = (value, expiry)
        logger.debug(f"Cache set: {key}")
    
    def get_or_compute(self, key: str, compute_func: Callable, 
                       ttl_seconds: Optional[int] = None) -> Any:
        """Get from cache or compute if not exists"""
        cached = self.get(key)
        if cached is not None:
            logger.debug(f"Cache hit: {key}")
            return cached
        
        logger.debug(f"Cache miss: {key}")
        value = compute_func()
        self.set(key, value, ttl_seconds)
        return value
    
    def clear(self):
        """Clear all cache"""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def get_stats(self) -> dict:
        """Get cache statistics"""
        return {
            'total_entries': len(self.cache),
            'ttl_seconds': self.ttl_seconds
        }


class RedisCache:
    """Redis cache manager (optional)"""
    
    def __init__(self, host: str = 'localhost', port: int = 6379, 
                 db: int = 0, ttl_seconds: int = 300):
        try:
            import redis
            self.redis_client = redis.Redis(
                host=host, port=port, db=db, decode_responses=True
            )
            self.redis_client.ping()
            self.available = True
            self.ttl_seconds = ttl_seconds
            logger.info("Redis connection established")
        except Exception as e:
            logger.warning(f"Redis not available: {str(e)}. Using in-memory cache.")
            self.available = False
            self.memory_cache = CacheManager(ttl_seconds)
    
    def get(self, key: str) -> Optional[Any]:
        """Get from Redis"""
        if not self.available:
            return self.memory_cache.get(key)
        
        try:
            value = self.redis_client.get(key)
            if value:
                return json.loads(value)
        except Exception as e:
            logger.error(f"Redis get error: {str(e)}")
        return None
    
    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None):
        """Set in Redis"""
        if not self.available:
            self.memory_cache.set(key, value, ttl_seconds)
            return
        
        try:
            ttl = ttl_seconds or self.ttl_seconds
            self.redis_client.setex(key, ttl, json.dumps(value))
            logger.debug(f"Redis set: {key}")
        except Exception as e:
            logger.error(f"Redis set error: {str(e)}")
    
    def clear(self):
        """Clear cache"""
        if self.available:
            try:
                self.redis_client.flushdb()
                logger.info("Redis cache cleared")
            except Exception as e:
                logger.error(f"Redis clear error: {str(e)}")
        else:
            self.memory_cache.clear()
