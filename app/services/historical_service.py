import json
from typing import Optional
from app.redis import CacheClient
from app.services import frankfurter
from app.schemas.currency import SeriesOut, FluctuationOut

SERIES_TTL = 21600  # 6 hours


async def get_series(
    from_date: str,
    to_date: str,
    base: str,
    symbols: Optional[str],
    redis: CacheClient,
) -> SeriesOut:
    cache_key = f"historical:series:{from_date}:{to_date}:{base}:{symbols or 'all'}"
    cached = await redis.get(cache_key)
    if cached:
        return SeriesOut(**json.loads(cached))

    upstream = await frankfurter.fetch_series(from_date, to_date, base, symbols)
    result = SeriesOut(
        base=upstream["base"],
        from_date=from_date,
        to_date=to_date,
        rates=upstream["rates"],
    )
    await redis.setex(cache_key, SERIES_TTL, json.dumps(result.model_dump()))
    return result


async def get_fluctuation(
    from_date: str,
    to_date: str,
    base: str,
    redis: CacheClient,
) -> FluctuationOut:
    cache_key = f"historical:fluctuation:{from_date}:{to_date}:{base}"
    cached = await redis.get(cache_key)
    if cached:
        return FluctuationOut(**json.loads(cached))

    upstream = await frankfurter.fetch_series(from_date, to_date, base)
    all_dates = sorted(upstream["rates"].keys())
    start_rates = upstream["rates"][all_dates[0]]
    end_rates   = upstream["rates"][all_dates[-1]]

    fluctuation = {}
    for currency in end_rates:
        if currency in start_rates:
            start = start_rates[currency]
            end   = end_rates[currency]
            change = round(end - start, 6)
            change_pct = round((change / start) * 100, 4) if start else 0
            fluctuation[currency] = {
                "start_rate":  start,
                "end_rate":    end,
                "change":      change,
                "change_pct":  change_pct,
            }

    result = FluctuationOut(
        base=base,
        from_date=from_date,
        to_date=to_date,
        rates=fluctuation,
    )
    await redis.setex(cache_key, SERIES_TTL, json.dumps(result.model_dump()))
    return result
