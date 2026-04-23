# Deployment Handover

## Overview

This service is a FastAPI currency API deployed on Render and published through RapidAPI.

Production traffic model:

- End users call RapidAPI.
- RapidAPI forwards requests to the Render backend.
- The backend validates RapidAPI with `X-RapidAPI-Proxy-Secret`.

Private operational path:

- The team can call the Render URL directly with `X-Owner-API-Key`.
- This is for admin/testing only and must not be shared with consumers.

There is no database in the current design.

## Current Auth Model

Public consumer path:

- Header expected from RapidAPI: `X-RapidAPI-Proxy-Secret`
- Backend setting: `RAPIDAPI_PROXY_SECRET`

Private owner/admin path:

- Header: `X-Owner-API-Key`
- Backend setting: `OWNER_API_KEY`

Auth logic is implemented in [app/dependencies.py](app/dependencies.py).

## Why `dev-key-local-001` Is Gone

`dev-key-local-001` belonged to the older database-backed API key system.
That older design required an `api_keys` table and direct key validation inside the app.

That is no longer needed because:

- consumers authenticate through RapidAPI, not directly against this app
- the backend now trusts RapidAPI's proxy-secret header
- the team can use `OWNER_API_KEY` for private direct access

## Required Environment Variables

- `REDIS_URL`
- `RAPIDAPI_PROXY_SECRET`
- `ENVIRONMENT`

Optional but recommended:

- `OWNER_API_KEY`

## Render Deployment

Render blueprint file:

- [render.yaml](render.yaml)

What it provisions:

- one Python web service
- one Render Key Value instance for Redis-compatible cache

Expected startup command:

```text
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Health check:

```text
/health
```

## RapidAPI Setup

1. Create the API in RapidAPI Provider Dashboard.
2. Set the backend/base URL to the Render service URL.
3. Add the `/v1/currencies`, `/v1/rates/*`, and `/v1/historical/*` endpoints.
4. Copy the RapidAPI proxy secret from the dashboard.
5. Set that exact value in Render as `RAPIDAPI_PROXY_SECRET`.
6. Publish plans on RapidAPI as needed.

Consumer rule:

- Consumers should only use RapidAPI-generated endpoints and credentials.
- Consumers should not know the Render secret values.

## Cache Behavior

Redis integration is in [app/redis.py](app/redis.py).

Normal behavior:

- The app stores cached responses in the Redis service pointed to by `REDIS_URL`.
- On Render, that should be the Key Value service from `render.yaml`.
- Cache is shared across instances if multiple app instances exist.

Fallback behavior:

- If Redis is down or unreachable, the app falls back to in-memory cache inside the running process.
- In-memory fallback is temporary, not shared, and cleared on restart.

Current cache keys:

- `currencies:all`
- `rates:latest:{base}:{symbols}`
- `rates:convert:{from}:{to}`
- `rates:date:{date}:{base}:{symbols}`
- `historical:series:{from}:{to}:{base}:{symbols}`
- `historical:fluctuation:{from}:{to}:{base}`

Cache write locations:

- currencies cache: [app/routers/currencies.py](app/routers/currencies.py)
- rates cache: [app/services/rates_service.py](app/services/rates_service.py)
- historical cache: [app/services/historical_service.py](app/services/historical_service.py)

## Smoke Tests

Health check:

```text
GET /health
```

Owner direct test:

```text
Header: X-Owner-API-Key: <OWNER_API_KEY>
GET /v1/currencies
```

Expected outcomes:

- `/health` returns `200`
- protected endpoints return `200` with a valid owner key
- protected endpoints return `401` without valid auth

## Incident Notes

If RapidAPI traffic fails but Render is healthy:

- verify `RAPIDAPI_PROXY_SECRET` in Render matches the RapidAPI dashboard secret
- test the Render URL directly with `X-Owner-API-Key`
- if direct owner access works, the issue is likely in RapidAPI config

If the app is slow:

- check Render service logs
- check whether Redis/Key Value is reachable
- if Redis is down, the app will still run but will use per-instance in-memory cache

If protected routes all return `401`:

- check whether `RAPIDAPI_PROXY_SECRET` is present on Render
- verify the RapidAPI proxy secret value is correct
- if using owner access, verify `OWNER_API_KEY` is set and matches the request header

If cached data looks stale:

- inspect TTL expectations in the service files
- restart only if necessary; most cache entries expire automatically

## Local Development

Use `.env` for local values.

Typical local direct testing:

- run `uvicorn app.main:app --reload`
- call protected endpoints with `X-Owner-API-Key`

RapidAPI-style local testing is also possible with `X-RapidAPI-Proxy-Secret`.
