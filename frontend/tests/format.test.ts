import { describe, expect, it } from "vitest";
import { formatCurrency, formatNumber, trendLabel } from "../src/format";

describe("formatCurrency", () => {
  it("formats a positive number as whole-dollar USD", () => {
    expect(formatCurrency(600000)).toBe("$600,000");
  });

  it("returns an em dash for null", () => {
    expect(formatCurrency(null)).toBe("—");
  });
});

describe("formatNumber", () => {
  it("formats with the requested decimal precision", () => {
    expect(formatNumber(45.678, 1)).toBe("45.7");
  });

  it("defaults to zero decimal places", () => {
    expect(formatNumber(12)).toBe("12");
  });

  it("returns an em dash for null", () => {
    expect(formatNumber(null)).toBe("—");
  });
});

describe("trendLabel", () => {
  it("describes each trend direction", () => {
    expect(trendLabel("increasing")).toMatch(/increasing/);
    expect(trendLabel("decreasing")).toMatch(/decreasing/);
    expect(trendLabel("stable")).toMatch(/stable/);
  });
});
