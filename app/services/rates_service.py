import json
from typing import Optional
from app.redis import CacheClient
from app.services import frankfurter
from app.schemas.currency import RatesOut, ConvertOut

RATES_TTL   = 3600      # 1 hour
CONVERT_TTL = 3600
HIST_TTL    = 86400     # 24 hours — historical is immutable


async def get_latest_rates(
    base: str,
    symbols: Optional[str],
    redis: CacheClient,
) -> RatesOut:
    cache_key = f"rates:latest:{base}:{symbols or 'all'}"
    cached = await redis.get(cache_key)
    if cached:
        data = json.loads(cached)
        return RatesOut(**data)

    upstream = await frankfurter.fetch_latest(base, symbols)
    result = RatesOut(
        base=upstream["base"],
        date=upstream["date"],
        rates=upstream["rates"],
    )
    await redis.setex(cache_key, RATES_TTL, json.dumps(result.model_dump()))
    return result


async def convert_currency(
    from_currency: str,
    to_currency: str,
    amount: float,
    redis: CacheClient,
) -> ConvertOut:
    cache_key = f"rates:convert:{from_currency}:{to_currency}"
    cached = await redis.get(cache_key)

    if cached:
        rate_data = json.loads(cached)
    else:
        upstream = await frankfurter.fetch_latest(from_currency, to_currency)
        rate_data = {
            "rate": upstream["rates"][to_currency],
            "date": upstream["date"],
        }
        await redis.setex(cache_key, CONVERT_TTL, json.dumps(rate_data))

    rate = rate_data["rate"]
    return ConvertOut(
        from_currency=from_currency,
        to_currency=to_currency,
        amount=amount,
        result=round(amount * rate, 6),
        rate=rate,
        date=rate_data["date"],
    )


async def get_rates_for_date(
    date: str,
    base: str,
    symbols: Optional[str],
    redis: CacheClient,
) -> RatesOut:
    cache_key = f"rates:date:{date}:{base}:{symbols or 'all'}"
    cached = await redis.get(cache_key)
    if cached:
        return RatesOut(**json.loads(cached))

    upstream = await frankfurter.fetch_historical(date, base, symbols)
    result = RatesOut(
        base=upstream["base"],
        date=upstream["date"],
        rates=upstream["rates"],
    )
    await redis.setex(cache_key, HIST_TTL, json.dumps(result.model_dump()))
    return result
