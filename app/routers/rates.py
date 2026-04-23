from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.dependencies import get_redis_dep, verify_rapidapi_request
from app.redis import CacheClient
from app.schemas.common import ApiResponse
from app.schemas.currency import ConvertOut, RatesOut
from app.services import rates_service

router = APIRouter(dependencies=[Depends(verify_rapidapi_request)])


@router.get("/latest", response_model=ApiResponse[RatesOut])
async def latest_rates(
    base:    str           = Query("USD", description="Base currency code"),
    symbols: Optional[str] = Query(None,  description="Comma-separated target currencies e.g. EUR,GBP,JPY"),
    redis:   CacheClient   = Depends(get_redis_dep),
):
    data = await rates_service.get_latest_rates(base.upper(), symbols, redis)
    return ApiResponse(data=data)


@router.get("/convert", response_model=ApiResponse[ConvertOut])
async def convert(
    from_currency: str   = Query(..., alias="from", description="Source currency"),
    to_currency:   str   = Query(..., alias="to",   description="Target currency"),
    amount:        float = Query(...,               description="Amount to convert"),
    redis:         CacheClient = Depends(get_redis_dep),
):
    data = await rates_service.convert_currency(
        from_currency.upper(), to_currency.upper(), amount, redis
    )
    return ApiResponse(data=data)


@router.get("/{date}", response_model=ApiResponse[RatesOut])
async def rates_for_date(
    date:    str,
    base:    str           = Query("USD"),
    symbols: Optional[str] = Query(None),
    redis:   CacheClient   = Depends(get_redis_dep),
):
    data = await rates_service.get_rates_for_date(date, base.upper(), symbols, redis)
    return ApiResponse(data=data)
