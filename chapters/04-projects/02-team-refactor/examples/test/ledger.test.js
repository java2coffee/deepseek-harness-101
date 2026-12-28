import test from "node:test";
import assert from "node:assert/strict";
import { summarizeLedger, formatCents } from "../src/ledger.js";

test("sums amounts by category", () => {
  const totals = summarizeLedger([
    { category: "food", amount: 1200 },
    { category: "travel", amount: 350 },
    { category: "food", amount: 275 },
  ]);
  assert.deepEqual(totals, { food: 1475, travel: 350 });
});

test("keeps negative amounts for refunds", () => {
  const totals = summarizeLedger([
    { category: "food", amount: 900 },
    { category: "food", amount: -250 },
  ]);
  assert.deepEqual(totals, { food: 650 });
});

test("falls back to uncategorized when category is missing", () => {
  assert.deepEqual(summarizeLedger([{ amount: 400 }]), { uncategorized: 400 });
});

test("returns an empty summary for an empty ledger", () => {
  assert.deepEqual(summarizeLedger([]), {});
});

test("ignores entries with a missing amount", () => {
  assert.deepEqual(
    summarizeLedger([
      { category: "food", amount: 1200 },
      { category: "food" },
      { category: "travel", amount: 500 },
    ]),
    { food: 1200, travel: 500 },
  );
});

test("formats positive cents", () => {
  assert.equal(formatCents(12345), "$123.45");
});

test("formats negative cents", () => {
  assert.equal(formatCents(-50), "-$0.50");
});
