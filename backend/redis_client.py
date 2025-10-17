import redis
import json
from typing import Optional, Any
from config import settings
import logging

logger = logging.getLogger(__name__)


class RedisClient:
    def __init__(self):
        self.client = redis.from_url(settings.redis_url, decode_responses=True)

    def set(self, key: str, value: Any, expire: Optional[int] = None) -> bool:
        """Set a key-value pair in Redis"""
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            return self.client.set(key, value, ex=expire)
        except Exception as e:
            logger.error(f"Error setting Redis key {key}: {e}")
            return False

    def get(self, key: str) -> Optional[Any]:
        """Get a value from Redis"""
        try:
            value = self.client.get(key)
            if value is None:
                return None
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        except Exception as e:
            logger.error(f"Error getting Redis key {key}: {e}")
            return None

    def delete(self, key: str) -> bool:
        """Delete a key from Redis"""
        try:
            return bool(self.client.delete(key))
        except Exception as e:
            logger.error(f"Error deleting Redis key {key}: {e}")
            return False

    def exists(self, key: str) -> bool:
        """Check if a key exists in Redis"""
        try:
            return bool(self.client.exists(key))
        except Exception as e:
            logger.error(f"Error checking Redis key {key}: {e}")
            return False

    def lpush(self, queue_name: str, item: Any) -> bool:
        """Push an item to the left of a list (queue)"""
        try:
            if isinstance(item, (dict, list)):
                item = json.dumps(item)
            return bool(self.client.lpush(queue_name, item))
        except Exception as e:
            logger.error(f"Error pushing to Redis queue {queue_name}: {e}")
            return False

    def rpop(self, queue_name: str) -> Optional[Any]:
        """Pop an item from the right of a list (queue)"""
        try:
            item = self.client.rpop(queue_name)
            if item is None:
                return None
            try:
                return json.loads(item)
            except json.JSONDecodeError:
                return item
        except Exception as e:
            logger.error(f"Error popping from Redis queue {queue_name}: {e}")
            return None

    def llen(self, queue_name: str) -> int:
        """Get the length of a list (queue)"""
        try:
            return self.client.llen(queue_name)
        except Exception as e:
            logger.error(f"Error getting queue length {queue_name}: {e}")
            return 0


# Global Redis client instance
redis_client = RedisClient()

