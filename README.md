# Currency API

FastAPI service for currency rates, conversion, and historical data backed by `frankfurter.dev`.

This version is set up for `RapidAPI-only` access:

- Render hosts the API.
- RapidAPI proxies consumer traffic to Render.
- The app trusts RapidAPI by validating `X-RapidAPI-Proxy-Secret`.
- An optional owner-only direct key exists for private testing and operations.
- No database is required.

## Environment Variables

- `REDIS_URL`: Redis or Render Key Value connection string.
- `RAPIDAPI_PROXY_SECRET`: The proxy secret shown in the RapidAPI provider dashboard.
- `OWNER_API_KEY`: Optional private key for direct owner/admin access outside RapidAPI.
- `ENVIRONMENT`: `development` or `production`.

Local development defaults live in `.env`.

## Redis Cache

Caching is handled in [app/redis.py](app/redis.py) through `redis.asyncio`.

If `REDIS_URL` points to Render Key Value, cache data is stored there and shared across app instances.
If Redis is unavailable, the app falls back to an in-memory cache inside the running process. That fallback is not shared and is lost on restart.

Current cache keys:

- `currencies:all` for the full currency list, TTL `86400` seconds.
- `rates:latest:{base}:{symbols}` for latest rates, TTL `3600` seconds.
- `rates:convert:{from}:{to}` for conversion rates, TTL `3600` seconds.
- `rates:date:{date}:{base}:{symbols}` for historical rates by date, TTL `86400` seconds.
- `historical:series:{from}:{to}:{base}:{symbols}` for time-series data, TTL `21600` seconds.
- `historical:fluctuation:{from}:{to}:{base}` for fluctuation data, TTL `21600` seconds.

## Deploy on Render

1. Push this repo to GitHub.
2. In Render, create a Blueprint and point it at this repo.
3. Render will create one web service and one Key Value instance from `render.yaml`.
4. When prompted, set `RAPIDAPI_PROXY_SECRET`.
5. Optionally set `OWNER_API_KEY` for private direct testing and emergency access.
6. Deploy.
7. Confirm `https://<your-service>.onrender.com/health` returns `{"status":"ok"}`.

## Connect RapidAPI

1. In RapidAPI Provider Dashboard, create or open your API.
2. Set the base URL to your Render service URL, for example `https://your-service.onrender.com`.
3. Add your endpoints using the `/v1/...` paths from this app.
4. In RapidAPI security settings, copy the API's proxy secret.
5. Set the same value in Render as `RAPIDAPI_PROXY_SECRET`.
6. RapidAPI will send `X-RapidAPI-Proxy-Secret` on each proxied request.
7. End users should only call the RapidAPI endpoints and should never be given `OWNER_API_KEY`.
8. The app rejects direct requests unless they carry either the valid RapidAPI proxy secret or the private owner key.

## Owner Access

`OWNER_API_KEY` is only for you or your team. It is not part of the consumer product.

Use it for:

- local development without going through RapidAPI
- direct Render testing during incidents
- smoke checks if RapidAPI config is broken

Use this header for private direct access:

```text
X-Owner-API-Key: owner-local-dev-001
```

## Legacy Note

The old `dev-key-local-001` value came from the previous database-backed auth model.
That model has been removed. It is no longer needed for production or for RapidAPI consumers.
`OWNER_API_KEY` is the replacement for private owner/admin access.

## Local Run

```bash
uvicorn app.main:app --reload
```

Use one of these headers when testing protected endpoints locally:

```text
X-RapidAPI-Proxy-Secret: replace-me-for-local-dev
X-Owner-API-Key: owner-local-dev-001
```
