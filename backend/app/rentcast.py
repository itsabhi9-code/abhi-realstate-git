"""RentCast API client.

Responsible only for talking to RentCast and normalizing its responses into
`SaleRecord` objects. It has no filtering/analysis logic of its own -- that
lives in `analysis.py` and is applied afterwards, so the analysis code can
be reused with any data source.
"""

import os
from typing import List, Optional

import requests

from .analysis import SaleRecord

RENTCAST_BASE_URL = "https://api.rentcast.io/v1"
REQUEST_TIMEOUT_SECONDS = 15


class RentCastError(RuntimeError):
    """Raised when the RentCast API request fails."""


def get_api_key() -> Optional[str]:
    return os.environ.get("RENTCAST_API_KEY")


def _headers() -> dict:
    api_key = get_api_key()
    if not api_key:
        raise RentCastError("RENTCAST_API_KEY is not set")
    return {"X-Api-Key": api_key, "Accept": "application/json"}


def _get(path: str, params: dict) -> list:
    response = requests.get(
        f"{RENTCAST_BASE_URL}{path}",
        headers=_headers(),
        params={k: v for k, v in params.items() if v is not None},
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    if response.status_code != 200:
        raise RentCastError(f"RentCast request to {path} failed: {response.status_code} {response.text}")
    data = response.json()
    return data if isinstance(data, list) else data.get("data", [])


def _from_property_record(row: dict) -> SaleRecord:
    """Property records carry authoritative sold price/date but usually no
    listing date or days-on-market."""
    square_feet = row.get("squareFootage")
    return SaleRecord(
        address=row.get("formattedAddress") or row.get("addressLine1"),
        property_type=row.get("propertyType"),
        square_feet=square_feet,
        bedrooms=row.get("bedrooms"),
        bathrooms=row.get("bathrooms"),
        sold_price=row.get("lastSalePrice"),
        sold_date=row.get("lastSaleDate"),
        listing_date=None,
        days_on_market=None,
    )


def _from_sale_listing(row: dict) -> SaleRecord:
    """Sale listings carry listing date / days-on-market. `removedDate` is
    used as an approximation of the sold date for listings that are no
    longer active."""
    return SaleRecord(
        address=row.get("formattedAddress") or row.get("addressLine1"),
        property_type=row.get("propertyType"),
        square_feet=row.get("squareFootage"),
        bedrooms=row.get("bedrooms"),
        bathrooms=row.get("bathrooms"),
        sold_price=row.get("price"),
        sold_date=row.get("removedDate"),
        listing_date=row.get("listedDate"),
        days_on_market=row.get("daysOnMarket"),
    )


def _normalize_address(address: Optional[str]) -> str:
    return (address or "").strip().lower()


def fetch_sale_records(
    *,
    zip_code: str,
    property_type: str,
    bedrooms: int,
    bathrooms: float,
    limit: int = 200,
) -> List[SaleRecord]:
    """Fetch and merge sold-property data with sale-listing data for a ZIP
    code, so the resulting records carry both sold price/date (from
    property records) and listing date / days-on-market (from sale
    listings) whenever RentCast has both for the same address.
    """
    property_rows = _get(
        "/properties",
        {
            "zipCode": zip_code,
            "propertyType": property_type,
            "bedrooms": bedrooms,
            "bathrooms": bathrooms,
            "limit": limit,
        },
    )
    listing_rows = _get(
        "/listings/sale",
        {
            "zipCode": zip_code,
            "propertyType": property_type,
            "bedrooms": bedrooms,
            "bathrooms": bathrooms,
            "status": "Inactive",
            "limit": limit,
        },
    )

    listings_by_address = {}
    for row in listing_rows:
        key = _normalize_address(row.get("formattedAddress") or row.get("addressLine1"))
        if key:
            listings_by_address[key] = row

    records = []
    for row in property_rows:
        record = _from_property_record(row)
        listing_row = listings_by_address.get(_normalize_address(record.address))
        if listing_row:
            record.listing_date = listing_row.get("listedDate")
            record.days_on_market = listing_row.get("daysOnMarket")
        records.append(record)

    return records
