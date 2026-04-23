from fastapi import APIRouter, Depends, Query

from app.dependencies import get_redis_dep, verify_rapidapi_request
from app.redis import CacheClient
from app.schemas.common import ApiResponse
from app.schemas.currency import FluctuationOut, SeriesOut
from app.services import historical_service

router = APIRouter(dependencies=[Depends(verify_rapidapi_request)])


@router.get("/series", response_model=ApiResponse[SeriesOut])
async def series(
    from_date: str           = Query(..., alias="from", description="Start date YYYY-MM-DD"),
    to_date:   str           = Query(..., alias="to",   description="End date YYYY-MM-DD"),
    base:      str           = Query("USD"),
    symbols:   str | None    = Query(None),
    redis:     CacheClient   = Depends(get_redis_dep),
):
    data = await historical_service.get_series(from_date, to_date, base.upper(), symbols, redis)
    return ApiResponse(data=data)


@router.get("/fluctuation", response_model=ApiResponse[FluctuationOut])
async def fluctuation(
    from_date: str   = Query(..., alias="from"),
    to_date:   str   = Query(..., alias="to"),
    base:      str   = Query("USD"),
    redis:     CacheClient = Depends(get_redis_dep),
):
    data = await historical_service.get_fluctuation(from_date, to_date, base.upper(), redis)
    return ApiResponse(data=data)
