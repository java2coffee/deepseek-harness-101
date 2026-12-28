import assert from "node:assert/strict";
import test from "node:test";

import { DEFAULT_GREETING, formatGreeting } from "../src/greeting.js";

test("uses the Hello default", () => {
  assert.equal(DEFAULT_GREETING, "Hello");
  assert.equal(formatGreeting("Ada"), "Hello, Ada!");
});

test("uses a configured greeting", () => {
  assert.equal(formatGreeting("Ada", "Hi there"), "Hi there, Ada!");
});

test("trims surrounding whitespace", () => {
  assert.equal(formatGreeting("  Ada  ", "  Hi  "), "Hi, Ada!");
});

test("rejects an empty name", () => {
  assert.throws(() => formatGreeting("   "), /name must not be empty/);
});

test("rejects an empty greeting", () => {
  assert.throws(() => formatGreeting("Ada", "   "), /greeting must not be empty/);
});
