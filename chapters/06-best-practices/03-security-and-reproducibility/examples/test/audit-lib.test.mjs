import test from "node:test";
import assert from "node:assert/strict";

import {
  isAllowedChange,
  readAuditConfig,
  scanText,
} from "../scripts/audit-lib.mjs";

test("detects a synthetic AWS-shaped access key", () => {
  const synthetic = ["AK", "IA", "ABCDEFGHIJKLMNOP"].join("");
  const findings = scanText(`aws_access_key_id = ${synthetic}`);
  assert.deepEqual(
    findings.map((finding) => finding.kind),
    ["aws-access-key"],
  );
});

test("ignores placeholder assignments", () => {
  const sample = ["api_key", " = ", '"', "example", "-not-a-real-key", '"'].join("");
  assert.deepEqual(scanText(sample), []);
});

test("reports line numbers without returning the value", () => {
  const synthetic = ["gh", "p_", "A".repeat(24)].join("");
  const findings = scanText(`line one\n${synthetic}`);
  assert.equal(findings[0].line, 2);
  assert.equal(findings[0].kind, "github-token");
});

test("allows only declared change paths", () => {
  const allowed = ["src/mask.js", "test/mask.test.js"];
  assert.equal(isAllowedChange("src/mask.js", allowed), true);
  assert.equal(isAllowedChange("scripts/audit.mjs", allowed), false);
});

test("normalizes a trailing slash directory allowance", () => {
  assert.equal(isAllowedChange("docs/checklist.md", ["docs/"]), true);
  assert.equal(isAllowedChange("scripts/audit.mjs", ["docs/"]), false);
});

test("rejects an invalid audit config", () => {
  assert.throws(() => readAuditConfig('{"allowedChangedPaths":"src/mask.js"}'));
});
