import asyncio
import httpx
from app.services import frankfurter

async def test_frankfurter():
    """Test if we're getting live data from Frankfurter API"""
    print("🔌 Testing Frankfurter API connection...\n")

    try:
        # Test 1: Get all currencies
        print("1️⃣  Fetching all currencies...")
        currencies = await frankfurter.fetch_currencies()
        print(f"   ✅ Response type: {type(currencies).__name__}")
        print(f"   Full response: {currencies}\n")

        # Test 2: Get latest rates
        print("2️⃣  Fetching latest rates (USD base)...")
        latest = await frankfurter.fetch_latest("USD", "EUR,GBP,JPY")
        print(f"   ✅ Got rates: {latest}\n")

        # Test 3: Get historical data
        print("3️⃣  Fetching historical rates for 2024-01-15...")
        historical = await frankfurter.fetch_historical("2024-01-15", "USD", "EUR,GBP")
        print(f"   ✅ Got data: {historical}\n")

        print("🎉 All tests passed! Live data is flowing from Frankfurter API!")

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_frankfurter())


