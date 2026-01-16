import socket
from typing import Optional
import redis.asyncio as redis

from app.log import logger


class RedisClientManager:
    """Simple Redis connection manager with basic optimization."""

    def __init__(self, redis_url: str):
        self.redis_url = redis_url
        self._redis: Optional[redis.Redis] = None

    async def initialize(self) -> None:
        """Initialize the Redis connection."""
        if self._redis is not None:
            return

        try:
            # Create a simple Redis connection with basic optimizations
            self._redis = redis.from_url(
                self.redis_url,
                decode_responses=True,
                socket_timeout=30,
                socket_connect_timeout=10,
                socket_keepalive=True,
                socket_keepalive_options={
                    socket.TCP_KEEPIDLE: 600,
                    socket.TCP_KEEPINTVL: 60,
                    socket.TCP_KEEPCNT: 3,
                },
                max_connections=50,
                retry_on_error=[
                    redis.ConnectionError,
                    redis.TimeoutError,
                ],
            )

            # Test the connection
            await self._redis.ping()

            logger.info("Simple Redis connection initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize Redis connection: {e}")

            import traceback
            logger.error(traceback.format_exc())

    async def close(self) -> None:
        """Close the Redis connection."""
        if self._redis:
            try:
                await self._redis.aclose()
            except Exception as e:
                logger.warning(f"Error closing Redis connection: {e}")
            finally:
                self._redis = None

        logger.info("Redis connection closed")

    @property
    def redis(self) -> redis.Redis:
        """Get the Redis client instance."""
        if self._redis is None:
            raise RuntimeError(
                "Redis connection not initialized. Call initialize() first."
            )
        return self._redis

    async def ping(self) -> bool:
        """Test Redis connectivity."""
        try:
            if self._redis is None:
                await self.initialize()
            result = await self._redis.ping()
            result = result is True or result == b"PONG" or result == "PONG"
            print(result)
            return result
        except Exception as e:
            logger.error(f"Redis ping failed: {e}")
            return False

    async def get_pool_stats(self) -> dict:
        """Get basic connection statistics."""
        if not self._redis:
            return {"status": "not_initialized"}

        try:
            # Test connection
            is_connected = await self.ping()
            return {
                "status": "connected" if is_connected else "disconnected",
                "max_connections": 50,  # Our configured max
                "created_connections": 1,  # Simple client uses single connection
                "available_connections": 1 if is_connected else 0,
                "in_use_connections": 0 if is_connected else 1,
                "connection_type": "simple_redis_client",
                "fallback_mode": True,
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "connection_type": "simple_redis_client",
                "fallback_mode": True,
            }
