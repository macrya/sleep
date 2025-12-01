"""
Redis cache utility functions.
"""

import json
import pickle
from typing import Optional, Any, Callable
from functools import wraps
import redis
from redis.exceptions import RedisError
import logging

from shared.config.settings import get_settings

logger = logging.getLogger(__name__)

# Redis client instance
_redis_client: Optional[redis.Redis] = None


def get_redis_client() -> redis.Redis:
    """Get or create Redis client."""
    global _redis_client

    if _redis_client is None:
        settings = get_settings()
        _redis_client = redis.from_url(
            settings.redis_url,
            max_connections=settings.redis_max_connections,
            socket_timeout=settings.redis_socket_timeout,
            socket_connect_timeout=settings.redis_socket_connect_timeout,
            decode_responses=False,  # We'll handle encoding/decoding
        )
        logger.info("Redis client initialized")

    return _redis_client


def set_cache(key: str, value: Any, ttl: Optional[int] = None) -> bool:
    """
    Set a value in cache.

    Args:
        key: Cache key
        value: Value to cache (will be pickled)
        ttl: Time to live in seconds (None for no expiry)

    Returns:
        True if successful, False otherwise
    """
    try:
        client = get_redis_client()
        serialized = pickle.dumps(value)

        if ttl:
            client.setex(key, ttl, serialized)
        else:
            client.set(key, serialized)

        logger.debug(f"Cache set: {key}")
        return True

    except RedisError as e:
        logger.error(f"Redis error setting cache key {key}: {e}")
        return False


def get_cache(key: str, default: Any = None) -> Any:
    """
    Get a value from cache.

    Args:
        key: Cache key
        default: Default value if key not found

    Returns:
        Cached value or default
    """
    try:
        client = get_redis_client()
        value = client.get(key)

        if value is None:
            logger.debug(f"Cache miss: {key}")
            return default

        logger.debug(f"Cache hit: {key}")
        return pickle.loads(value)

    except RedisError as e:
        logger.error(f"Redis error getting cache key {key}: {e}")
        return default


def delete_cache(key: str) -> bool:
    """
    Delete a key from cache.

    Args:
        key: Cache key to delete

    Returns:
        True if deleted, False otherwise
    """
    try:
        client = get_redis_client()
        result = client.delete(key)
        logger.debug(f"Cache deleted: {key}")
        return bool(result)

    except RedisError as e:
        logger.error(f"Redis error deleting cache key {key}: {e}")
        return False


def delete_pattern(pattern: str) -> int:
    """
    Delete all keys matching a pattern.

    Args:
        pattern: Pattern to match (e.g., "user:*")

    Returns:
        Number of keys deleted
    """
    try:
        client = get_redis_client()
        keys = client.keys(pattern)

        if keys:
            deleted = client.delete(*keys)
            logger.debug(f"Deleted {deleted} keys matching pattern: {pattern}")
            return deleted

        return 0

    except RedisError as e:
        logger.error(f"Redis error deleting pattern {pattern}: {e}")
        return 0


def cache_exists(key: str) -> bool:
    """Check if a cache key exists."""
    try:
        client = get_redis_client()
        return bool(client.exists(key))
    except RedisError as e:
        logger.error(f"Redis error checking key {key}: {e}")
        return False


def cache_ttl(key: str) -> int:
    """Get TTL of a cache key in seconds."""
    try:
        client = get_redis_client()
        return client.ttl(key)
    except RedisError as e:
        logger.error(f"Redis error getting TTL for {key}: {e}")
        return -1


def cached(ttl: Optional[int] = None, key_prefix: str = ""):
    """
    Decorator to cache function results.

    Args:
        ttl: Time to live in seconds
        key_prefix: Prefix for cache keys

    Example:
        @cached(ttl=300, key_prefix="user")
        def get_user(user_id: int):
            return db.query(User).get(user_id)
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            cache_key = f"{key_prefix}:{func.__name__}:{args}:{kwargs}"

            # Try to get from cache
            result = get_cache(cache_key)
            if result is not None:
                return result

            # Call function and cache result
            result = func(*args, **kwargs)
            if result is not None:
                set_cache(cache_key, result, ttl)

            return result

        return wrapper
    return decorator


class CacheManager:
    """Cache manager for organized cache operations."""

    def __init__(self, namespace: str):
        """
        Initialize cache manager with a namespace.

        Args:
            namespace: Namespace for cache keys (e.g., "user", "transaction")
        """
        self.namespace = namespace
        self.client = get_redis_client()

    def _make_key(self, key: str) -> str:
        """Create namespaced cache key."""
        return f"{self.namespace}:{key}"

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache."""
        return set_cache(self._make_key(key), value, ttl)

    def get(self, key: str, default: Any = None) -> Any:
        """Get value from cache."""
        return get_cache(self._make_key(key), default)

    def delete(self, key: str) -> bool:
        """Delete value from cache."""
        return delete_cache(self._make_key(key))

    def clear_namespace(self) -> int:
        """Clear all keys in this namespace."""
        return delete_pattern(f"{self.namespace}:*")

    def exists(self, key: str) -> bool:
        """Check if key exists."""
        return cache_exists(self._make_key(key))


# Common cache managers
transactions_cache = CacheManager("transaction")
users_cache = CacheManager("user")
mpesa_cache = CacheManager("mpesa")
analytics_cache = CacheManager("analytics")
