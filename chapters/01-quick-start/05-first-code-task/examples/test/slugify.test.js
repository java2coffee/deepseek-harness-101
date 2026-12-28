import test from "node:test";
import assert from "node:assert/strict";
import { slugify } from "../src/slugify.js";

test("lowercases words and joins them with hyphens", () => {
  assert.equal(slugify("Hello DeepSeek Harness"), "hello-deepseek-harness");
});

test("trims and collapses punctuation runs", () => {
  assert.equal(slugify("  Release, v0.4!  "), "release-v0-4");
});

test("keeps digits", () => {
  assert.equal(slugify("Version 2026"), "version-2026");
});
