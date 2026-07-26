from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

app = FastAPI(title="Proration Calculator")


class ProrationRequest(BaseModel):
    old_price: float
    new_price: float
    days_remaining: float
    days_in_actual_month: float = Field(gt=0)
    spec: Literal["v1", "v2"]


class ProrationResponse(BaseModel):
    charge: float


@app.post("/proration", response_model=ProrationResponse)
def calculate_proration(req: ProrationRequest):
    price_diff = req.new_price - req.old_price

    if req.spec == "v1":
        # Legacy rule: divisor is always exactly 30, regardless of the
        # actual number of days in the billing month.
        divisor = 30
    elif req.spec == "v2":
        # Corrected rule: divisor is the actual number of days in the
        # billing month (handles Feb, 31-day months, leap years, etc.)
        divisor = req.days_in_actual_month
    else:
        # Unreachable due to Literal validation, but kept defensive.
        raise HTTPException(status_code=400, detail="Invalid spec")

    charge = price_diff * (req.days_remaining / divisor)
    return ProrationResponse(charge=charge)


@app.get("/health")
def health():
    return {"status": "ok"}