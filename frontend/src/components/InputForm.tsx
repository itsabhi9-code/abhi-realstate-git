import { FormEvent, useState } from "react";
import type { AnalyzeRequest } from "../types";

const PROPERTY_TYPES = ["Single Family", "Condo", "Townhouse", "Multi-Family", "Manufactured", "Land"];

interface Props {
  onSubmit: (request: AnalyzeRequest) => void;
  isLoading: boolean;
}

const DEFAULT_STATE = {
  zip_code: "60614",
  property_type: "Single Family",
  square_feet: "2000",
  bedrooms: "3",
  bathrooms: "2",
  months: "12",
  sqft_tolerance: "500",
};

export function InputForm({ onSubmit, isLoading }: Props) {
  const [form, setForm] = useState(DEFAULT_STATE);

  function update<K extends keyof typeof DEFAULT_STATE>(key: K, value: string) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    onSubmit({
      zip_code: form.zip_code.trim(),
      property_type: form.property_type,
      square_feet: Number(form.square_feet),
      bedrooms: Number(form.bedrooms),
      bathrooms: Number(form.bathrooms),
      months: Number(form.months),
      sqft_tolerance: Number(form.sqft_tolerance),
    });
  }

  return (
    <form className="input-form" onSubmit={handleSubmit}>
      <div className="field">
        <label htmlFor="zip_code">ZIP code</label>
        <input
          id="zip_code"
          value={form.zip_code}
          onChange={(e) => update("zip_code", e.target.value)}
          required
          pattern="\d{5}"
          title="5-digit ZIP code"
        />
      </div>

      <div className="field">
        <label htmlFor="property_type">Property type</label>
        <select
          id="property_type"
          value={form.property_type}
          onChange={(e) => update("property_type", e.target.value)}
        >
          {PROPERTY_TYPES.map((type) => (
            <option key={type} value={type}>
              {type}
            </option>
          ))}
        </select>
      </div>

      <div className="field">
        <label htmlFor="square_feet">Square feet</label>
        <input
          id="square_feet"
          type="number"
          min={1}
          value={form.square_feet}
          onChange={(e) => update("square_feet", e.target.value)}
          required
        />
      </div>

      <div className="field">
        <label htmlFor="bedrooms">Bedrooms</label>
        <input
          id="bedrooms"
          type="number"
          min={0}
          value={form.bedrooms}
          onChange={(e) => update("bedrooms", e.target.value)}
          required
        />
      </div>

      <div className="field">
        <label htmlFor="bathrooms">Bathrooms</label>
        <input
          id="bathrooms"
          type="number"
          min={0}
          step={0.5}
          value={form.bathrooms}
          onChange={(e) => update("bathrooms", e.target.value)}
          required
        />
      </div>

      <div className="field">
        <label htmlFor="months">Analysis period (months)</label>
        <input
          id="months"
          type="number"
          min={1}
          max={60}
          value={form.months}
          onChange={(e) => update("months", e.target.value)}
          required
        />
      </div>

      <div className="field">
        <label htmlFor="sqft_tolerance">Sq ft tolerance (+/-)</label>
        <input
          id="sqft_tolerance"
          type="number"
          min={0}
          value={form.sqft_tolerance}
          onChange={(e) => update("sqft_tolerance", e.target.value)}
          required
        />
      </div>

      <button type="submit" disabled={isLoading}>
        {isLoading ? "Analyzing…" : "Analyze"}
      </button>
    </form>
  );
}
