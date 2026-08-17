"""Core comparable-sales filtering and analysis logic.

This module has no knowledge of RentCast (or any other data provider). It
operates purely on `SaleRecord` objects, so it can be tested and reused with
any data source (RentCast API, the local mock dataset, a different provider,
etc.).
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from statistics import mean, median
from typing import List, Optional


@dataclass
class SaleRecord:
    """A single (potential) comparable sale, normalized to a common shape."""

    address: Optional[str] = None
    property_type: Optional[str] = None
    square_feet: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[float] = None
    sold_price: Optional[float] = None
    sold_date: Optional[str] = None  # ISO date string, e.g. "2025-03-14"
    listing_date: Optional[str] = None
    days_on_market: Optional[int] = None

    @property
    def price_per_sqft(self) -> Optional[float]:
        if self.sold_price and self.square_feet:
            return round(self.sold_price / self.square_feet, 2)
        return None


def _parse_date(value: Optional[str]):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "")).date()
    except ValueError:
        return None


def filter_comparables(
    records: List[SaleRecord],
    *,
    property_type: str,
    bedrooms: int,
    bathrooms: float,
    square_feet: float,
    months: int,
    sqft_tolerance: float,
    as_of: Optional[datetime] = None,
) -> List[SaleRecord]:
    """Apply the comparable-sale matching rules.

    A record qualifies when it has a sold price and sold date, was sold
    within the trailing `months` months, matches the ZIP-scoped property
    type / bedroom / bathroom counts exactly, and falls within
    `square_feet` +/- `sqft_tolerance`.

    Note: callers are expected to have already scoped `records` to the
    requested ZIP code (the data source is queried by ZIP).
    """
    now = (as_of or datetime.now(timezone.utc)).date()
    cutoff = now - timedelta(days=months * 30)
    low, high = square_feet - sqft_tolerance, square_feet + sqft_tolerance

    matches = []
    for record in records:
        if record.sold_price is None or record.sold_date is None:
            continue
        sold_date = _parse_date(record.sold_date)
        if sold_date is None or sold_date < cutoff or sold_date > now:
            continue
        if record.property_type is None or record.property_type.strip().lower() != property_type.strip().lower():
            continue
        if record.bedrooms != bedrooms:
            continue
        if record.bathrooms != bathrooms:
            continue
        if record.square_feet is None or not (low <= record.square_feet <= high):
            continue
        matches.append(record)

    return matches


def compute_summary(records: List[SaleRecord]) -> dict:
    prices = [r.sold_price for r in records if r.sold_price is not None]
    ppsf = [r.price_per_sqft for r in records if r.price_per_sqft is not None]
    dom = [r.days_on_market for r in records if r.days_on_market is not None]

    return {
        "count": len(records),
        "average_sold_price": round(mean(prices), 2) if prices else None,
        "median_sold_price": round(median(prices), 2) if prices else None,
        "average_price_per_sqft": round(mean(ppsf), 2) if ppsf else None,
        "average_days_on_market": round(mean(dom), 1) if dom else None,
        "lowest_sale_price": min(prices) if prices else None,
        "highest_sale_price": max(prices) if prices else None,
    }


def compute_monthly_trend(records: List[SaleRecord]) -> List[dict]:
    buckets: dict = {}
    for record in records:
        sold_date = _parse_date(record.sold_date)
        if sold_date is None:
            continue
        key = f"{sold_date.year:04d}-{sold_date.month:02d}"
        buckets.setdefault(key, []).append(record)

    trend = []
    for key in sorted(buckets.keys()):
        recs = buckets[key]
        prices = [r.sold_price for r in recs if r.sold_price is not None]
        ppsf = [r.price_per_sqft for r in recs if r.price_per_sqft is not None]
        dom = [r.days_on_market for r in recs if r.days_on_market is not None]
        trend.append(
            {
                "month": key,
                "sales_count": len(recs),
                "average_sold_price": round(mean(prices), 2) if prices else None,
                "average_price_per_sqft": round(mean(ppsf), 2) if ppsf else None,
                "average_days_on_market": round(mean(dom), 1) if dom else None,
            }
        )
    return trend


def determine_trend_direction(trend: List[dict], threshold: float = 0.03) -> str:
    """Compare the first and last months with data to classify the trend.

    `threshold` is the minimum fractional change (default 3%) required to
    call the trend increasing/decreasing rather than stable.
    """
    points = [p["average_sold_price"] for p in trend if p["average_sold_price"] is not None]
    if len(points) < 2 or points[0] == 0:
        return "stable"

    change = (points[-1] - points[0]) / points[0]
    if change > threshold:
        return "increasing"
    if change < -threshold:
        return "decreasing"
    return "stable"
