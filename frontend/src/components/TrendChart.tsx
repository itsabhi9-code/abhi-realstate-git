import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { formatCurrency, formatNumber } from "../format";
import type { MonthlyTrendPoint } from "../types";

interface Props {
  trend: MonthlyTrendPoint[];
}

interface MiniChartProps {
  title: string;
  dataKey: keyof MonthlyTrendPoint;
  trend: MonthlyTrendPoint[];
  formatter: (value: number | null) => string;
}

function MiniLineChart({ title, dataKey, trend, formatter }: MiniChartProps) {
  return (
    <div className="mini-chart">
      <div className="mini-chart-title">{title}</div>
      <ResponsiveContainer width="100%" height={140}>
        <LineChart data={trend} margin={{ top: 8, right: 12, bottom: 0, left: 12 }}>
          <XAxis
            dataKey="month"
            tick={{ fontSize: 11, fill: "var(--text-muted)" }}
            axisLine={{ stroke: "var(--baseline)" }}
            tickLine={false}
          />
          <YAxis hide domain={["auto", "auto"]} />
          <Tooltip
            formatter={(value) => formatter(Number(value))}
            labelFormatter={(label) => label}
            contentStyle={{
              background: "var(--surface-1)",
              border: "1px solid var(--border)",
              borderRadius: 6,
              fontSize: 12,
            }}
          />
          <Line
            type="monotone"
            dataKey={dataKey}
            stroke="var(--series-1)"
            strokeWidth={2}
            dot={{ r: 3, fill: "var(--series-1)" }}
            activeDot={{ r: 5 }}
            connectNulls
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export function TrendChart({ trend }: Props) {
  if (trend.length === 0) {
    return <p className="empty-state">No monthly trend data available for these criteria.</p>;
  }

  return (
    <div>
      <div className="mini-chart-grid">
        <MiniLineChart title="Average sold price" dataKey="average_sold_price" trend={trend} formatter={formatCurrency} />
        <MiniLineChart title="Average $/sq ft" dataKey="average_price_per_sqft" trend={trend} formatter={formatCurrency} />
        <MiniLineChart title="Number of sales" dataKey="sales_count" trend={trend} formatter={(v) => formatNumber(v)} />
        <MiniLineChart title="Average days on market" dataKey="average_days_on_market" trend={trend} formatter={(v) => formatNumber(v, 1)} />
      </div>

      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Month</th>
              <th className="num">Sales</th>
              <th className="num">Avg Sold Price</th>
              <th className="num">Avg $/Sq Ft</th>
              <th className="num">Avg Days on Market</th>
            </tr>
          </thead>
          <tbody>
            {trend.map((point) => (
              <tr key={point.month}>
                <td>{point.month}</td>
                <td className="num">{point.sales_count}</td>
                <td className="num">{formatCurrency(point.average_sold_price)}</td>
                <td className="num">{formatCurrency(point.average_price_per_sqft)}</td>
                <td className="num">{formatNumber(point.average_days_on_market, 1)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
