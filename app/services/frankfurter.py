import httpx
from fastapi import HTTPException
from typing import Optional

BASE_URL = "https://api.frankfurter.dev/v2"

async def _get(path: str, params: Optional[dict] = None) -> dict:
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{BASE_URL}{path}", params=params)
            response.raise_for_status()
            return response.json()
        except httpx.TimeoutException:
            raise HTTPException(status_code=504, detail="Upstream Frankfurter API timed out")
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=502, detail=f"Upstream error: {e.response.status_code}")


def _convert_rates_list_to_dict(data: list, base: str, date: str, symbols: Optional[str] = None) -> dict:
    """Convert Frankfurter's list response to dict format"""
    symbol_set = set(symbols.split(",")) if symbols else None

    rates = {}
    for item in data:
        quote = item.get("quote")
        if symbol_set is None or quote in symbol_set:
            rates[quote] = item.get("rate")

    return {
        "base": base,
        "date": date,
        "rates": rates
    }


async def fetch_latest(base: str, symbols: Optional[str] = None) -> dict:
    """Fetch latest rates. Frankfurter returns all rates, so we filter if symbols provided"""
    params = {"base": base}
    response = await _get("/rates", params)

    # Frankfurter returns a list; convert to our expected format
    if isinstance(response, list) and len(response) > 0:
        date = response[0].get("date")
        return _convert_rates_list_to_dict(response, base, date, symbols)
    return response


async def fetch_historical(date: str, base: str, symbols: Optional[str] = None) -> dict:
    """Fetch historical rates for a specific date"""
    params = {"base": base, "date": date}
    response = await _get("/rates", params)

    # Frankfurter returns a list; convert to our expected format
    if isinstance(response, list) and len(response) > 0:
        return _convert_rates_list_to_dict(response, base, date, symbols)
    return response


async def fetch_series(from_date: str, to_date: str, base: str, symbols: Optional[str] = None) -> dict:
    """Fetch time series data"""
    params = {"base": base, "from": from_date, "to": to_date}
    response = await _get("/rates", params)

    # Frankfurter returns a list; group by date
    if isinstance(response, list):
        by_date = {}
        for item in response:
            item_date = item.get("date")
            if item_date not in by_date:
                by_date[item_date] = {}
            quote = item.get("quote")
            if symbols is None or quote in symbols.split(","):
                by_date[item_date][quote] = item.get("rate")

        return {
            "base": base,
            "rates": by_date
        }
    return response


async def fetch_currencies() -> dict:
    return await _get("/currencies")