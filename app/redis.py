import logging
import time
from typing import Protocol

from redis.asyncio import Redis, from_url
from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import TimeoutError as RedisTimeoutError

from app.config import settings

logger = logging.getLogger(__name__)


class CacheClient(Protocol):
    async def get(self, key: str) -> str | None: ...
    async def setex(self, key: str, ttl: int, value: str) -> None: ...
    async def incr(self, key: str) -> int: ...
    async def expireat(self, key: str, when: int) -> None: ...


class InMemoryCache:
    def __init__(self) -> None:
        self._values: dict[str, tuple[str, float | None]] = {}

    def _cleanup(self, key: str) -> None:
        value = self._values.get(key)
        if not value:
            return

        _, expires_at = value
        if expires_at is not None and expires_at <= time.time():
            self._values.pop(key, None)

    async def get(self, key: str) -> str | None:
        self._cleanup(key)
        value = self._values.get(key)
        return value[0] if value else None

    async def setex(self, key: str, ttl: int, value: str) -> None:
        self._values[key] = (value, time.time() + ttl)

    async def incr(self, key: str) -> int:
        self._cleanup(key)
        current, expires_at = self._values.get(key, ("0", None))
        next_value = int(current) + 1
        self._values[key] = (str(next_value), expires_at)
        return next_value

    async def expireat(self, key: str, when: int) -> None:
        self._cleanup(key)
        if key not in self._values:
            return

        value, _ = self._values[key]
        self._values[key] = (value, float(when))


class SafeRedis:
    def __init__(self, client: Redis) -> None:
        self._client = client
        self._fallback = InMemoryCache()
        self._warned = False

    def _warn_once(self, error: Exception) -> None:
        if self._warned:
            return

        logger.warning(
            "Redis unavailable at %s; using in-memory fallback. Error: %s",
            settings.redis_url,
            error,
        )
        self._warned = True

    async def get(self, key: str) -> str | None:
        try:
            return await self._client.get(key)
        except (RedisConnectionError, RedisTimeoutError, OSError) as error:
            self._warn_once(error)
            return await self._fallback.get(key)

    async def setex(self, key: str, ttl: int, value: str) -> None:
        try:
            await self._client.setex(key, ttl, value)
        except (RedisConnectionError, RedisTimeoutError, OSError) as error:
            self._warn_once(error)
            await self._fallback.setex(key, ttl, value)

    async def incr(self, key: str) -> int:
        try:
            return await self._client.incr(key)
        except (RedisConnectionError, RedisTimeoutError, OSError) as error:
            self._warn_once(error)
            return await self._fallback.incr(key)

    async def expireat(self, key: str, when: int) -> None:
        try:
            await self._client.expireat(key, when)
        except (RedisConnectionError, RedisTimeoutError, OSError) as error:
            self._warn_once(error)
            await self._fallback.expireat(key, when)


redis_client: CacheClient = SafeRedis(from_url(settings.redis_url, decode_responses=True))


async def get_redis() -> CacheClient:
    return redis_client
