from datetime import datetime

from app.analysis import (
    SaleRecord,
    compute_monthly_trend,
    compute_summary,
    determine_trend_direction,
    filter_comparables,
)

AS_OF = datetime(2025, 8, 16)


def make_record(**overrides) -> SaleRecord:
    defaults = dict(
        address="123 Main St",
        property_type="Single Family",
        square_feet=2000,
        bedrooms=3,
        bathrooms=2,
        sold_price=600000,
        sold_date="2025-06-01",
        listing_date="2025-04-01",
        days_on_market=45,
    )
    defaults.update(overrides)
    return SaleRecord(**defaults)


def filter_default(records, **overrides):
    params = dict(
        property_type="Single Family",
        bedrooms=3,
        bathrooms=2,
        square_feet=2000,
        months=12,
        sqft_tolerance=500,
        as_of=AS_OF,
    )
    params.update(overrides)
    return filter_comparables(records, **params)


def test_matches_within_sqft_tolerance():
    records = [make_record(square_feet=1500), make_record(square_feet=2500)]
    result = filter_default(records)
    assert len(result) == 2


def test_rejects_outside_sqft_tolerance():
    records = [make_record(square_feet=1499), make_record(square_feet=2501)]
    result = filter_default(records)
    assert result == []


def test_sqft_tolerance_is_configurable():
    records = [make_record(square_feet=1800)]
    assert filter_default(records, sqft_tolerance=100) == []
    assert len(filter_default(records, sqft_tolerance=500)) == 1


def test_rejects_mismatched_property_type():
    records = [make_record(property_type="Condo")]
    assert filter_default(records) == []


def test_rejects_mismatched_bedrooms_or_bathrooms():
    records = [make_record(bedrooms=4), make_record(bathrooms=3)]
    assert filter_default(records) == []


def test_rejects_sales_outside_analysis_period():
    records = [make_record(sold_date="2024-01-01")]
    assert filter_default(records, months=12) == []


def test_rejects_records_missing_price_or_date():
    records = [make_record(sold_price=None), make_record(sold_date=None)]
    assert filter_default(records) == []


def test_price_per_sqft_is_derived():
    record = make_record(sold_price=600000, square_feet=2000)
    assert record.price_per_sqft == 300.0


def test_price_per_sqft_none_when_missing_inputs():
    assert make_record(sold_price=None).price_per_sqft is None
    assert make_record(square_feet=None).price_per_sqft is None


def test_compute_summary_basic_stats():
    records = [
        make_record(sold_price=500000, square_feet=2000, days_on_market=30),
        make_record(sold_price=600000, square_feet=2000, days_on_market=50),
    ]
    summary = compute_summary(records)
    assert summary["count"] == 2
    assert summary["average_sold_price"] == 550000
    assert summary["median_sold_price"] == 550000
    assert summary["average_price_per_sqft"] == 275.0
    assert summary["average_days_on_market"] == 40.0
    assert summary["lowest_sale_price"] == 500000
    assert summary["highest_sale_price"] == 600000


def test_compute_summary_empty_list():
    summary = compute_summary([])
    assert summary["count"] == 0
    assert summary["average_sold_price"] is None


def test_compute_monthly_trend_buckets_by_month():
    records = [
        make_record(sold_date="2025-01-15", sold_price=500000),
        make_record(sold_date="2025-01-20", sold_price=520000),
        make_record(sold_date="2025-02-05", sold_price=550000),
    ]
    trend = compute_monthly_trend(records)
    assert [p["month"] for p in trend] == ["2025-01", "2025-02"]
    assert trend[0]["sales_count"] == 2
    assert trend[0]["average_sold_price"] == 510000
    assert trend[1]["sales_count"] == 1


def test_trend_direction_increasing():
    trend = [
        {"average_sold_price": 500000},
        {"average_sold_price": 560000},
    ]
    assert determine_trend_direction(trend) == "increasing"


def test_trend_direction_decreasing():
    trend = [
        {"average_sold_price": 560000},
        {"average_sold_price": 500000},
    ]
    assert determine_trend_direction(trend) == "decreasing"


def test_trend_direction_stable_within_threshold():
    trend = [
        {"average_sold_price": 500000},
        {"average_sold_price": 505000},
    ]
    assert determine_trend_direction(trend) == "stable"


def test_trend_direction_stable_with_insufficient_data():
    assert determine_trend_direction([]) == "stable"
    assert determine_trend_direction([{"average_sold_price": 500000}]) == "stable"
