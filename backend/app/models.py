"""Pydantic request/response schemas for the API layer."""

from typing import List, Optional

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    zip_code: str = Field(..., min_length=1, examples=["60614"])
    property_type: str = Field(..., examples=["Single Family"])
    square_feet: float = Field(..., gt=0)
    bedrooms: int = Field(..., ge=0)
    bathrooms: float = Field(..., ge=0)
    months: int = Field(12, gt=0, le=60, description="Analysis period, in months")
    sqft_tolerance: float = Field(500, ge=0, description="+/- square footage window")


class ComparableSale(BaseModel):
    address: Optional[str] = None
    property_type: Optional[str] = None
    square_feet: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[float] = None
    sold_price: Optional[float] = None
    price_per_sqft: Optional[float] = None
    days_on_market: Optional[int] = None
    listing_date: Optional[str] = None
    sold_date: Optional[str] = None


class SummaryStats(BaseModel):
    count: int
    average_sold_price: Optional[float] = None
    median_sold_price: Optional[float] = None
    average_price_per_sqft: Optional[float] = None
    average_days_on_market: Optional[float] = None
    lowest_sale_price: Optional[float] = None
    highest_sale_price: Optional[float] = None


class MonthlyTrendPoint(BaseModel):
    month: str
    sales_count: int
    average_sold_price: Optional[float] = None
    average_price_per_sqft: Optional[float] = None
    average_days_on_market: Optional[float] = None


class AnalyzeResponse(BaseModel):
    summary: SummaryStats
    comparables: List[ComparableSale]
    trend: List[MonthlyTrendPoint]
    trend_direction: str
    data_source: str
