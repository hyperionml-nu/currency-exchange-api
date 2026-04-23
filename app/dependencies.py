from secrets import compare_digest

from fastapi import HTTPException, Request

from app.config import settings
from app.redis import CacheClient


async def get_redis_dep() -> CacheClient:
    from app.redis import redis_client

    return redis_client


async def verify_rapidapi_request(
    request: Request,
) -> None:
    owner_api_key = request.headers.get("x-owner-api-key")
    rapidapi_proxy_secret = request.headers.get("x-rapidapi-proxy-secret")

    # Private owner/admin bypass for direct testing and operations.
    if settings.owner_api_key and owner_api_key:
        if compare_digest(owner_api_key, settings.owner_api_key):
            return
        raise HTTPException(status_code=401, detail="Invalid owner API key")

    if rapidapi_proxy_secret and compare_digest(
        rapidapi_proxy_secret,
        settings.rapidapi_proxy_secret,
    ):
        return

    raise HTTPException(status_code=401, detail="Unauthorized request")
