import json

from fastapi import APIRouter, Depends

from app.dependencies import get_redis_dep, verify_rapidapi_request
from app.redis import CacheClient
from app.schemas.common import ApiResponse
from app.schemas.currency import CurrenciesOut
from app.services import frankfurter

router = APIRouter(dependencies=[Depends(verify_rapidapi_request)])

CURRENCIES_TTL = 86400  # 24 hours


@router.get("", response_model=ApiResponse[CurrenciesOut])
async def list_currencies(redis: CacheClient = Depends(get_redis_dep)):
    cache_key = "currencies:all"
    cached = await redis.get(cache_key)
    if cached:
        return ApiResponse(data=CurrenciesOut(currencies=json.loads(cached)))

    upstream = await frankfurter.fetch_currencies()

    # Convert list to dict {code: name}
    if isinstance(upstream, list):
        currencies_dict = {item["iso_code"]: item["name"] for item in upstream}
    else:
        currencies_dict = upstream

    await redis.setex(cache_key, CURRENCIES_TTL, json.dumps(currencies_dict))
    return ApiResponse(data=CurrenciesOut(currencies=currencies_dict))
