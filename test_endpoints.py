"""Test all API endpoints with live Frankfurter data."""

import asyncio
import os

import httpx

API_URL = "http://localhost:8000"
OWNER_API_KEY = os.getenv("OWNER_API_KEY")
PROXY_SECRET = os.getenv("RAPIDAPI_PROXY_SECRET", "replace-me-for-local-dev")
CLIENT_TIMEOUT = httpx.Timeout(30.0, connect=5.0)


def _print_header(title: str) -> None:
    print("\n" + title)


def _print_success(message: str) -> None:
    print(f"   OK   {message}")


def _print_failure(message: str) -> None:
    print(f"   FAIL {message}")


async def _request(
    client: httpx.AsyncClient,
    path: str,
    *,
    headers: dict[str, str],
    params: dict[str, str] | None = None,
) -> tuple[httpx.Response | None, dict | None]:
    try:
        response = await client.get(f"{API_URL}{path}", params=params, headers=headers)
    except httpx.RequestError as exc:
        _print_failure(f"{exc.__class__.__name__}: {exc}")
        return None, None

    try:
        payload = response.json()
    except ValueError:
        payload = None

    return response, payload


def _auth_headers() -> dict[str, str]:
    if OWNER_API_KEY:
        return {"X-Owner-API-Key": OWNER_API_KEY}
    return {"X-RapidAPI-Proxy-Secret": PROXY_SECRET}


async def test_endpoints() -> None:
    failures = 0

    async with httpx.AsyncClient(timeout=CLIENT_TIMEOUT) as client:
        headers = _auth_headers()

        print("=" * 60)
        print("TESTING CURRENCY API WITH LIVE FRANKFURTER DATA")
        print("=" * 60)

        _print_header("0. GET /health")
        resp, payload = await _request(client, "/health", headers={})
        if resp is None:
            failures += 1
        elif resp.status_code == 200 and payload:
            _print_success(f"Status 200 | Response: {payload}")
        else:
            failures += 1
            _print_failure(f"Status {resp.status_code}: {resp.text}")

        _print_header("1. GET /v1/currencies")
        resp, payload = await _request(client, "/v1/currencies", headers=headers)
        if resp is None:
            failures += 1
        elif resp.status_code == 200 and payload:
            currencies = payload.get("data", {}).get("currencies", {})
            sample = list(currencies.items())[:2]
            _print_success(f"Status 200 | Got {len(currencies)} currencies")
            print(f"   Sample: {sample if sample else 'N/A'}")
        else:
            failures += 1
            _print_failure(f"Status {resp.status_code}: {resp.text}")

        _print_header("6. GET /v1/historical/fluctuation?from=2024-04-15&to=2024-04-20&base=USD")
        resp, payload = await _request(
            client,
            "/v1/historical/fluctuation",
            params={"from": "2024-04-15", "to": "2024-04-20", "base": "USD"},
            headers=headers,
        )
        if resp is None:
            failures += 1
        elif resp.status_code == 200 and payload:
            data = payload["data"]
            sample = dict(list(data["rates"].items())[:3])
            _print_success("Status 200")
            print(f"   Date range: {data['from_date']} to {data['to_date']}")
            print(f"   Sample fluctuation: {sample}")
        else:
            failures += 1
            _print_failure(f"Status {resp.status_code}: {resp.text}")

        _print_header("2. GET /v1/rates/latest?base=USD&symbols=EUR,GBP,JPY")
        resp, payload = await _request(
            client,
            "/v1/rates/latest",
            params={"base": "USD", "symbols": "EUR,GBP,JPY"},
            headers=headers,
        )
        if resp is None:
            failures += 1
        elif resp.status_code == 200 and payload:
            data = payload["data"]
            _print_success("Status 200")
            print(f"   Rates: {data['rates']}")
            print(f"   Date: {data['date']}")
        else:
            failures += 1
            _print_failure(f"Status {resp.status_code}: {resp.text}")

        _print_header("3. GET /v1/rates/convert?from=USD&to=EUR&amount=100")
        resp, payload = await _request(
            client,
            "/v1/rates/convert",
            params={"from": "USD", "to": "EUR", "amount": "100"},
            headers=headers,
        )
        if resp is None:
            failures += 1
        elif resp.status_code == 200 and payload:
            data = payload["data"]
            _print_success("Status 200")
            print(f"   {data['amount']} {data['from_currency']} = {data['result']} {data['to_currency']}")
            print(f"   Rate: {data['rate']}")
        else:
            failures += 1
            _print_failure(f"Status {resp.status_code}: {resp.text}")

        _print_header("4. GET /v1/rates/2024-01-15?base=USD")
        resp, payload = await _request(
            client,
            "/v1/rates/2024-01-15",
            params={"base": "USD"},
            headers=headers,
        )
        if resp is None:
            failures += 1
        elif resp.status_code == 200 and payload:
            data = payload["data"]
            _print_success("Status 200")
            print(f"   Date: {data['date']}")
            print(f"   Rates: {dict(list(data['rates'].items())[:5])} ...")
        else:
            failures += 1
            _print_failure(f"Status {resp.status_code}: {resp.text}")

        _print_header("5. GET /v1/historical/series?from=2024-04-15&to=2024-04-20&base=USD&symbols=EUR,GBP")
        resp, payload = await _request(
            client,
            "/v1/historical/series",
            params={"from": "2024-04-15", "to": "2024-04-20", "base": "USD", "symbols": "EUR,GBP"},
            headers=headers,
        )
        if resp is None:
            failures += 1
        elif resp.status_code == 200 and payload:
            data = payload["data"]
            dates = list(data["rates"].keys())
            _print_success("Status 200")
            print(f"   Date range: {data['from_date']} to {data['to_date']}")
            print(f"   Dates available: {dates}")
            if dates:
                print(f"   Sample rates for {dates[0]}: {data['rates'][dates[0]]}")
        else:
            failures += 1
            _print_failure(f"Status {resp.status_code}: {resp.text}")

    print("\n" + "=" * 60)
    if failures:
        print(f"TEST RUN COMPLETE WITH {failures} FAILURE(S)")
        print("=" * 60)
        raise SystemExit(1)

    print("ALL TESTS COMPLETE - LIVE DATA FLOWING")
    print("=" * 60)


asyncio.run(test_endpoints())
