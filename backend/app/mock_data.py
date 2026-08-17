"""Small local mock dataset used when RENTCAST_API_KEY is not configured.

This lets the app be developed and tested end-to-end without a live
RentCast subscription. The data is synthetic but shaped exactly like the
normalized `SaleRecord` records the RentCast client produces, so the
analysis logic behaves identically regardless of the data source.

Sale dates are expressed as "days ago" (rather than fixed calendar dates)
and resolved relative to the current time each time the dataset is
requested, so the sample data always falls within a trailing-12-month
analysis window no matter when the app is run.
"""

from datetime import datetime, timedelta, timezone

from .analysis import SaleRecord

# (days_ago_sold, days_on_market, address, square_feet, sold_price)
# 60614, Single Family, 3bd/2ba, prices trending up over the trailing year.
_ZIP_60614_3BD_2BA_SFH = [
    (10, 46, "1200 N Wells St, Chicago, IL 60614", 1950, 615000),
    (28, 47, "1435 W Fullerton Ave, Chicago, IL 60614", 2050, 632000),
    (55, 43, "2100 N Halsted St, Chicago, IL 60614", 1800, 590000),
    (78, 46, "1850 N Sheffield Ave, Chicago, IL 60614", 2200, 648000),
    (127, 45, "1330 W Webster Ave, Chicago, IL 60614", 1975, 608000),
    (167, 46, "1600 N Clybourn Ave, Chicago, IL 60614", 2100, 601000),
    (209, 56, "1955 N Bissell St, Chicago, IL 60614", 1700, 575000),
    (255, 65, "2222 N Racine Ave, Chicago, IL 60614", 2000, 588000),
    (292, 69, "1700 N Dayton St, Chicago, IL 60614", 1900, 570000),
    (335, 67, "1450 W Wrightwood Ave, Chicago, IL 60614", 2150, 582000),
]

# Records that intentionally fail one matching rule each, to exercise the
# filtering logic against a realistic, mixed result set.
_ZIP_60614_EXCLUDED = [
    # sqft too far outside the default +/-500 tolerance
    (20, 61, "900 W Armitage Ave, Chicago, IL 60614", "Single Family", 3, 2, 3200, 780000),
    # wrong property type
    (20, 47, "1300 N Cleveland Ave, Chicago, IL 60614", "Condo", 3, 2, 2000, 540000),
    # wrong bedroom count
    (45, 52, "1100 W Dickens Ave, Chicago, IL 60614", "Single Family", 4, 2, 1980, 660000),
    # sold more than 12 months ago
    (400, 65, "1500 N Orchard St, Chicago, IL 60614", "Single Family", 3, 2, 2020, 599000),
]


def _iso(days_ago: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days_ago)).date().isoformat()


def _build_60614_dataset() -> list:
    records = []
    for days_ago, days_on_market, address, square_feet, sold_price in _ZIP_60614_3BD_2BA_SFH:
        records.append(
            SaleRecord(
                address=address,
                property_type="Single Family",
                square_feet=square_feet,
                bedrooms=3,
                bathrooms=2,
                sold_price=sold_price,
                sold_date=_iso(days_ago),
                listing_date=_iso(days_ago + days_on_market),
                days_on_market=days_on_market,
            )
        )
    for days_ago, days_on_market, address, property_type, bedrooms, bathrooms, square_feet, sold_price in _ZIP_60614_EXCLUDED:
        records.append(
            SaleRecord(
                address=address,
                property_type=property_type,
                square_feet=square_feet,
                bedrooms=bedrooms,
                bathrooms=bathrooms,
                sold_price=sold_price,
                sold_date=_iso(days_ago),
                listing_date=_iso(days_ago + days_on_market),
                days_on_market=days_on_market,
            )
        )
    return records


def get_mock_sales(zip_code: str) -> list:
    """Return mock sale records for a ZIP code.

    The sample dataset represents ZIP 60614; other ZIP codes return an
    empty list so the "no comparable sales found" path is also exercised.
    """
    if zip_code.strip() != "60614":
        return []
    return _build_60614_dataset()
