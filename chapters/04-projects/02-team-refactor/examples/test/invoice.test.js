import test from "node:test";
import assert from "node:assert/strict";
import { invoiceTotalCents, renderInvoice, renderInvoiceTotal } from "../src/invoice.js";

const lines = [
  { description: "Design", amount: 1250, quantity: 2 },
  { description: "Hosting", amount: 9999, quantity: 1 },
  { description: "Refund credit", amount: -500, quantity: 3 },
];

test("computes invoice totals from amount and quantity", () => {
  assert.equal(invoiceTotalCents(lines), 10999);
});

test("renders invoice lines with money and quantity", () => {
  assert.deepEqual(renderInvoice(lines), [
    "Design x2: $25.00",
    "Hosting x1: $99.99",
    "Refund credit x3: -$15.00",
  ]);
});

test("renders the invoice total", () => {
  assert.equal(renderInvoiceTotal(lines), "Total: $109.99");
});
