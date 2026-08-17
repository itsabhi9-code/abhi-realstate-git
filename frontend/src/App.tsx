import { useState } from "react";
import { analyzeComparables } from "./api";
import { ComparablesTable } from "./components/ComparablesTable";
import { InputForm } from "./components/InputForm";
import { SummaryCards } from "./components/SummaryCards";
import { TrendChart } from "./components/TrendChart";
import type { AnalyzeRequest, AnalyzeResponse } from "./types";

export default function App() {
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(request: AnalyzeRequest) {
    setIsLoading(true);
    setError(null);
    try {
      const response = await analyzeComparables(request);
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
      setResult(null);
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="app">
      <header>
        <h1>Comparable Sales Analyzer</h1>
        <p className="subtitle">Find and analyze comparable home sales within a ZIP code.</p>
      </header>

      <InputForm onSubmit={handleSubmit} isLoading={isLoading} />

      {error && <p className="error-banner">{error}</p>}

      {result && (
        <>
          <p className="data-source-note">
            Data source: <strong>{result.data_source === "mock" ? "local mock dataset" : "RentCast API"}</strong>
          </p>

          <h2>Summary</h2>
          <SummaryCards summary={result.summary} trendDirection={result.trend_direction} />

          <h2>Comparable Sales</h2>
          <ComparablesTable comparables={result.comparables} />

          <h2>12-Month Trend</h2>
          <TrendChart trend={result.trend} />
        </>
      )}
    </div>
  );
}
