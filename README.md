# Currency Exchange API

FastAPI service for exchange rates, currency conversion, and historical currency data powered by `api.frankfurter.dev`.

For deployment ownership, operations, and incident recovery, see `HANDOVER.md`.

## Current implementation

- Framework: FastAPI
- Upstream data source: `api.frankfurter.dev`
- Cache layer: Redis via `redis.asyncio`
- Redis failure mode: falls back to in-memory cache if Redis is unreachable
- Database: not used

## Authentication

Protected endpoints accept one of these headers:

- `X-RapidAPI-Proxy-Secret: <RAPIDAPI_PROXY_SECRET>`
- `X-Owner-API-Key: <OWNER_API_KEY>`

`/health` is public.

`X-Owner-API-Key` is for private direct testing and operational access. Public consumers should go through RapidAPI.

## Environment variables

Required:

- `REDIS_URL`
- `RAPIDAPI_PROXY_SECRET`

Optional:

- `OWNER_API_KEY`
- `ENVIRONMENT` defaults to `development`

## Local development

Create and activate a virtual environment, then install dependencies:

```bash
pip install -r requirements.txt
```

Create a local `.env` file with:

```env
REDIS_URL=redis://localhost:6379
RAPIDAPI_PROXY_SECRET=replace-me-for-local-dev
OWNER_API_KEY=owner-local-dev-001
ENVIRONMENT=development
```

Start the API:

```bash
uvicorn app.main:app --reload --port 8000
```

Useful local URLs:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
- Health check: `http://127.0.0.1:8000/health`

Example auth headers for local testing:

```text
X-RapidAPI-Proxy-Secret: replace-me-for-local-dev
X-Owner-API-Key: owner-local-dev-001
```

## API endpoints

Public:

- `GET /health`
  Returns `{"status": "ok"}`.

Protected:

- `GET /v1/currencies`
  Returns a currency code to currency name map.

- `GET /v1/rates/latest`
  Query params:
  `base` optional, defaults to `USD`
  `symbols` optional, comma-separated list such as `EUR,GBP,JPY`

- `GET /v1/rates/convert`
  Query params:
  `from` required
  `to` required
  `amount` required

- `GET /v1/rates/{date}`
  Path param:
  `date` required in `YYYY-MM-DD` format
  Query params:
  `base` optional, defaults to `USD`
  `symbols` optional, comma-separated list

- `GET /v1/historical/series`
  Query params:
  `from` required in `YYYY-MM-DD` format
  `to` required in `YYYY-MM-DD` format
  `base` optional, defaults to `USD`
  `symbols` optional, comma-separated list

- `GET /v1/historical/fluctuation`
  Query params:
  `from` required in `YYYY-MM-DD` format
  `to` required in `YYYY-MM-DD` format
  `base` optional, defaults to `USD`

## Response shape

Protected endpoints return a wrapper like this:

```json
{
  "success": true,
  "data": {},
  "meta": {
    "source": "frankfurter.dev",
    "cached_at": null
  }
}
```

## Cache behavior

Redis-backed cache keys currently used by the implementation:

- `currencies:all`
- `rates:latest:{base}:{symbols}`
- `rates:convert:{from}:{to}`
- `rates:date:{date}:{base}:{symbols}`
- `historical:series:{from}:{to}:{base}:{symbols}`
- `historical:fluctuation:{from}:{to}:{base}`

If Redis is unavailable, the app logs a warning once and uses an in-memory fallback cache for the running process.

## Render deployment

This repo includes `render.yaml` with:

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`
- One Python web service
- One Render Key Value instance for Redis-compatible cache

Set these environment variables in Render:

- `RAPIDAPI_PROXY_SECRET` required
- `OWNER_API_KEY` optional
- `ENVIRONMENT=production`
- `REDIS_URL` is supplied from the Key Value service by `render.yaml`

## RapidAPI setup

Current implementation supports RapidAPI proxy-secret validation, but this repo does not implement a separate RapidAPI-specific OpenAPI document such as `/openapi.rapidapi.json`.

Recommended setup:

1. Deploy the service on Render.
2. In RapidAPI, set the base URL to your Render service URL.
3. Configure RapidAPI to send the proxy secret header.
4. Set the same proxy secret value in Render as `RAPIDAPI_PROXY_SECRET`.
5. Publish the implemented `/v1/...` endpoints from this service.
