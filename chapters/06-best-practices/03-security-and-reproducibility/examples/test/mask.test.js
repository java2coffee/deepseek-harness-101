import test from "node:test";
import assert from "node:assert/strict";

import { maskSecret } from "../src/mask.js";

test("masks the middle of a long secret", () => {
  assert.equal(maskSecret("abcdefgh"), "ab****gh");
});

test("keeps two characters at each edge", () => {
  assert.equal(maskSecret("abcdef"), "ab****ef");
});

test("masks short secrets completely", () => {
  assert.equal(maskSecret("abcd"), "****");
});

test("masks exactly five characters", () => {
  assert.equal(maskSecret("abcde"), "ab****de");
});

test("handles an empty value", () => {
  assert.equal(maskSecret(""), "");
});
