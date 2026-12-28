import test from "node:test";
import assert from "node:assert/strict";
import { slugify } from "../src/slugify.js";

test("lowercases words and joins them with hyphens", () => {
  assert.equal(slugify("Hello DeepSeek Harness"), "hello-deepseek-harness");
});

test("keeps digits", () => {
  assert.equal(slugify("Version 2026"), "version-2026");
});

test("collapses repeated separators", () => {
  assert.equal(slugify("Hello -- World"), "hello-world");
});

test("trims all leading and trailing separators", () => {
  assert.equal(slugify("  Trim me  "), "trim-me");
});

test("returns an empty string for empty input", () => {
  assert.equal(slugify(""), "");
});
