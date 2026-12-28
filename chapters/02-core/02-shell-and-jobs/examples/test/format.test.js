import test from "node:test";
import assert from "node:assert/strict";
import { formatTick } from "../src/format.js";

test("formats a tick line", () => {
  assert.equal(formatTick("demo", 3), "demo tick=3");
});

test("keeps the label", () => {
  assert.equal(formatTick("heartbeat", 1), "heartbeat tick=1");
});
