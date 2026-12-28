import test from "node:test";
import assert from "node:assert/strict";

import { formatReleaseNote, summarizeChange } from "../packages/demo/src/demo.js";

test("summarizes a non-empty change", () => {
  assert.equal(summarizeChange("  Add release helper  "), "Add release helper");
});

test("falls back for an empty change", () => {
  assert.equal(summarizeChange(""), "No user-visible change.");
});

test("formats a versioned release note", () => {
  assert.equal(formatReleaseNote("0.1.0", "Add release helper"), "v0.1.0: Add release helper");
});
