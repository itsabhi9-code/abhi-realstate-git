export interface AnalyzeRequest {
  zip_code: string;
  property_type: string;
  square_feet: number;
  bedrooms: number;
  bathrooms: number;
  months: number;
  sqft_tolerance: number;
}

export interface ComparableSale {
  address: string | null;
  property_type: string | null;
  square_feet: number | null;
  bedrooms: number | null;
  bathrooms: number | null;
  sold_price: number | null;
  price_per_sqft: number | null;
  days_on_market: number | null;
  listing_date: string | null;
  sold_date: string | null;
}

export interface SummaryStats {
  count: number;
  average_sold_price: number | null;
  median_sold_price: number | null;
  average_price_per_sqft: number | null;
  average_days_on_market: number | null;
  lowest_sale_price: number | null;
  highest_sale_price: number | null;
}

export interface MonthlyTrendPoint {
  month: string;
  sales_count: number;
  average_sold_price: number | null;
  average_price_per_sqft: number | null;
  average_days_on_market: number | null;
}

export type TrendDirection = "increasing" | "decreasing" | "stable";

export interface AnalyzeResponse {
  summary: SummaryStats;
  comparables: ComparableSale[];
  trend: MonthlyTrendPoint[];
  trend_direction: TrendDirection;
  data_source: "rentcast" | "mock";
}
