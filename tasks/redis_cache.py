import os
import redis

# Initialize Redis client for caching checksums
redis_client = redis.Redis(
    host=os.getenv('REDIS_HOST'),
    port=int(os.getenv('REDIS_PORT', 6379)),
    password=os.getenv('REDIS_PASSWORD'),
    decode_responses=True
)

def get_checksum(key):
    """Retrieve checksum from cache by key."""
    return redis_client.get(f"checksum:{key}")

def set_checksum(key, checksum, ex=3600):
    """Store checksum in cache with expiration."""
    redis_client.set(f"checksum:{key}", checksum, ex=ex)
