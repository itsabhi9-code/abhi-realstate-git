import { formatCurrency, formatNumber, trendLabel } from "../format";
import type { SummaryStats, TrendDirection } from "../types";

interface Props {
  summary: SummaryStats;
  trendDirection: TrendDirection;
}

export function SummaryCards({ summary, trendDirection }: Props) {
  const cards = [
    { label: "Comparable sales", value: formatNumber(summary.count) },
    { label: "Average sold price", value: formatCurrency(summary.average_sold_price) },
    { label: "Median sold price", value: formatCurrency(summary.median_sold_price) },
    { label: "Average $/sq ft", value: formatCurrency(summary.average_price_per_sqft) },
    { label: "Average days on market", value: formatNumber(summary.average_days_on_market, 1) },
    { label: "Lowest sale price", value: formatCurrency(summary.lowest_sale_price) },
    { label: "Highest sale price", value: formatCurrency(summary.highest_sale_price) },
  ];

  return (
    <section>
      <div className="summary-grid">
        {cards.map((card) => (
          <div className="summary-card" key={card.label}>
            <div className="summary-label">{card.label}</div>
            <div className="summary-value">{card.value}</div>
          </div>
        ))}
      </div>
      <p className={`trend-banner trend-${trendDirection}`}>{trendLabel(trendDirection)}</p>
    </section>
  );
}
