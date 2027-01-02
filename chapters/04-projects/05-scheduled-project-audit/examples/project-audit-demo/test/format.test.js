import assert from "node:assert/strict";
import test from "node:test";

import { formatAmount } from "../src/format.js";

test("formats a positive amount", () => {
  assert.equal(formatAmount(123450), "$1234.50");
});

test("formats a negative amount", () => {
  assert.equal(formatAmount(-5), "-$0.05");
});

test("rejects a non-integer input", () => {
  assert.throws(() => formatAmount(1.5), /safe integer/);
});
