import type { TrendDirection } from "./types";

export function formatCurrency(value: number | null): string {
  if (value === null) return "—";
  return value.toLocaleString("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  });
}

export function formatNumber(value: number | null, digits = 0): string {
  if (value === null) return "—";
  return value.toLocaleString("en-US", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
}

export function trendLabel(direction: TrendDirection): string {
  switch (direction) {
    case "increasing":
      return "Prices are generally increasing";
    case "decreasing":
      return "Prices are generally decreasing";
    case "stable":
      return "Prices are generally stable";
  }
}
