import type { AnalyzeRequest, AnalyzeResponse } from "./types";

export async function analyzeComparables(request: AnalyzeRequest): Promise<AnalyzeResponse> {
  const response = await fetch("/api/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const body = await response.text();
    throw new Error(`Analysis request failed (${response.status}): ${body}`);
  }

  return response.json() as Promise<AnalyzeResponse>;
}
