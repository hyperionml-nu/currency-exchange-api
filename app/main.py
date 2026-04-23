from fastapi import FastAPI
from app.routers import rates, historical, currencies

app = FastAPI(
    title="Currency Exchange API",
    description="Live exchange rates, conversion, and historical data powered by Frankfurter (ECB)",
    version="1.0.0",
)

app.include_router(currencies.router, prefix="/v1/currencies", tags=["Currencies"])
app.include_router(rates.router,      prefix="/v1/rates",      tags=["Rates"])
app.include_router(historical.router, prefix="/v1/historical", tags=["Historical"])

@app.get("/health")
async def health():
    return {"status": "ok"}