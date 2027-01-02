import test from "node:test";
import assert from "node:assert/strict";
import { renderMonthlyReport } from "../src/report.js";

test("renders a monthly report with grouped totals", () => {
  const report = renderMonthlyReport([
    { category: "food", amount: 1200 },
    { category: "food", amount: 50 },
    { category: "travel", amount: 123456 },
  ]);
  assert.deepEqual(report, ["food: $12.50", "travel: $1,234.56"]);
});

test("renders refunds with a leading minus sign", () => {
  const report = renderMonthlyReport([
    { category: "food", amount: 500 },
    { category: "food", amount: -1250 },
  ]);
  assert.deepEqual(report, ["food: -$7.50"]);
});
