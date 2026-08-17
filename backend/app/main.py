import os
import sys
from contextlib import asynccontextmanager
from dataclasses import asdict
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

load_dotenv()

from . import db, mock_data, rentcast
from .analysis import (
    SaleRecord,
    compute_monthly_trend,
    compute_summary,
    determine_trend_direction,
    filter_comparables,
)
from .models import AnalyzeRequest, AnalyzeResponse

CACHE_TTL_SECONDS = 60 * 60  # 1 hour


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="Real Estate Comparable Sales API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _rentcast_available() -> bool:
    """RentCast support is fully implemented (see rentcast.py/db.py) but
    switched off by default so the app always runs on the static mock
    dataset with zero network calls. To use live data: set
    RENTCAST_ENABLED=true and RENTCAST_API_KEY=<key> -- no code changes
    needed."""
    enabled = os.environ.get("RENTCAST_ENABLED", "false").lower() == "true"
    return enabled and bool(rentcast.get_api_key())


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "data_source": "rentcast" if _rentcast_available() else "mock"}


def _load_sale_records(request: AnalyzeRequest) -> tuple[list[SaleRecord], str]:
    """Return (records, data_source). Uses the static mock dataset unless
    RentCast is explicitly enabled and an API key is configured."""
    if not _rentcast_available():
        return mock_data.get_mock_sales(request.zip_code), "mock"

    cache_key = f"{request.zip_code}|{request.property_type}|{request.bedrooms}|{request.bathrooms}"
    cached = db.get_cached(cache_key, CACHE_TTL_SECONDS)
    if cached is not None:
        return [SaleRecord(**row) for row in cached], "rentcast"

    records = rentcast.fetch_sale_records(
        zip_code=request.zip_code,
        property_type=request.property_type,
        bedrooms=request.bedrooms,
        bathrooms=request.bathrooms,
    )
    db.set_cached(cache_key, [asdict(r) for r in records])
    return records, "rentcast"


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    records, data_source = _load_sale_records(request)

    comparables = filter_comparables(
        records,
        property_type=request.property_type,
        bedrooms=request.bedrooms,
        bathrooms=request.bathrooms,
        square_feet=request.square_feet,
        months=request.months,
        sqft_tolerance=request.sqft_tolerance,
    )

    summary = compute_summary(comparables)
    trend = compute_monthly_trend(comparables)
    trend_direction = determine_trend_direction(trend)

    return AnalyzeResponse(
        summary=summary,
        comparables=[
            {**asdict(record), "price_per_sqft": record.price_per_sqft} for record in comparables
        ],
        trend=trend,
        trend_direction=trend_direction,
        data_source=data_source,
    )


# When a built frontend is bundled alongside the backend (see the packaged
# .exe build), serve it directly so the whole app runs as a single process
# with no separate Node/Vite server. Declared last so it never shadows the
# /api routes above. Absent during normal `uvicorn app.main:app` dev usage.
_frontend_dist = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)) / "frontend_dist"
if _frontend_dist.is_dir():
    app.mount("/", StaticFiles(directory=_frontend_dist, html=True), name="frontend")
