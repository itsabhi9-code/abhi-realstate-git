import { formatCurrency, formatNumber } from "../format";
import type { ComparableSale } from "../types";

interface Props {
  comparables: ComparableSale[];
}

export function ComparablesTable({ comparables }: Props) {
  if (comparables.length === 0) {
    return <p className="empty-state">No comparable sales found for these criteria.</p>;
  }

  return (
    <div className="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>Address</th>
            <th className="num">Sq Ft</th>
            <th className="num">Beds</th>
            <th className="num">Baths</th>
            <th className="num">Sold Price</th>
            <th className="num">$/Sq Ft</th>
            <th className="num">Days Listed</th>
            <th>Sold Date</th>
          </tr>
        </thead>
        <tbody>
          {comparables.map((comp, index) => (
            <tr key={`${comp.address ?? "unknown"}-${index}`}>
              <td>{comp.address ?? "—"}</td>
              <td className="num">{formatNumber(comp.square_feet)}</td>
              <td className="num">{comp.bedrooms ?? "—"}</td>
              <td className="num">{comp.bathrooms ?? "—"}</td>
              <td className="num">{formatCurrency(comp.sold_price)}</td>
              <td className="num">{formatCurrency(comp.price_per_sqft)}</td>
              <td className="num">{comp.days_on_market ?? "—"}</td>
              <td>{comp.sold_date ?? "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
