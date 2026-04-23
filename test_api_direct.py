import httpx
import asyncio

async def test_direct():
    """Test Frankfurter API directly"""
    base_url = "https://api.frankfurter.dev/v2"

    async with httpx.AsyncClient(timeout=10.0) as client:
        # Test 1: Latest rates
        print("Testing /rates endpoint directly...")
        resp = await client.get(f"{base_url}/rates", params={"base": "USD", "symbols": "EUR,GBP"})
        print(f"Status: {resp.status_code}")
        print(f"Response: {resp.json()}\n")

        # Test 2: Historical rates
        print("Testing /rates with date...")
        resp = await client.get(f"{base_url}/rates", params={"base": "USD", "date": "2024-01-15"})
        print(f"Status: {resp.status_code}")
        print(f"Response: {resp.json()}\n")

asyncio.run(test_direct())

