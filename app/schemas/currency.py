from pydantic import BaseModel
from typing import Optional
from datetime import date

class RatesOut(BaseModel):
    base:   str
    date:   str
    rates:  dict[str, float]

class ConvertOut(BaseModel):
    from_currency: str
    to_currency:   str
    amount:        float
    result:        float
    rate:          float
    date:          str

class SeriesOut(BaseModel):
    base:      str
    from_date: str
    to_date:   str
    rates:     dict[str, dict[str, float]]  # date -> {currency -> rate}

class FluctuationOut(BaseModel):
    base:      str
    from_date: str
    to_date:   str
    rates:     dict[str, dict]  # currency -> {start_rate, end_rate, change, change_pct}

class CurrenciesOut(BaseModel):
    currencies: dict[str, str]  # code -> name