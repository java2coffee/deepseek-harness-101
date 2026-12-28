#!/usr/bin/env node
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { basename, join } from "node:path";

import { isAllowedChange, readAuditConfig, scanText } from "./audit-lib.mjs";

const root = process.cwd();

function git(args) {
  return spawnSync("git", ["-C", root, ...args], {
    encoding: "utf-8",
  });
}

function runTests() {
  const args = ["--test"];
  if (process.env.AUDIT_VERBOSE !== "1") {
    args.push("--test-reporter=dot");
  }
  const result = spawnSync(process.execPath, args, {
    cwd: root,
    encoding: "utf-8",
  });
  if (result.stdout) process.stdout.write(result.stdout);
  if (result.stderr) process.stderr.write(result.stderr);
  return result.status === 0;
}

function changedFiles() {
  const tracked = git(["diff", "--name-only", "HEAD"]);
  if (tracked.status !== 0) {
    throw new Error(tracked.stderr.trim() || "git diff failed");
  }
  const untracked = git(["ls-files", "--others", "--exclude-standard"]);
  if (untracked.status !== 0) {
    throw new Error(untracked.stderr.trim() || "git ls-files failed");
  }
  return [
    ...new Set(
      `${tracked.stdout}\n${untracked.stdout}`
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean),
    ),
  ].sort();
}

function scanRepository() {
  const files = git(["ls-files"]);
  const untracked = git(["ls-files", "--others", "--exclude-standard"]);
  const candidates = [
    ...new Set(
      `${files.stdout}\n${untracked.stdout}`
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean),
    ),
  ];
  const findings = [];
  let scanned = 0;
  for (const file of candidates) {
    let text;
    try {
      text = readFileSync(join(root, file), "utf-8");
    } catch {
      continue;
    }
    if (text.includes("\u0000")) continue;
    scanned += 1;
    for (const finding of scanText(text)) {
      findings.push({ file, ...finding });
    }
  }
  return { scanned, findings };
}

let testsPass = false;
let scopePass = false;
let secretsPass = false;
let changed = [];
let scan = { scanned: 0, findings: [] };

try {
  const config = readAuditConfig(
    readFileSync(join(root, "audit.config.json"), "utf-8"),
  );
  testsPass = runTests();
  changed = changedFiles();
  scopePass = changed.every((file) =>
    isAllowedChange(file, config.allowedChangedPaths),
  );
  scan = scanRepository();
  secretsPass = scan.findings.length === 0;

  console.log("\nDSH acceptance audit");
  console.log(`Repository: ${basename(root)}`);
  console.log("Test command: node --test");
  console.log(`Tests: ${testsPass ? "PASS" : "FAIL"} (exit ${testsPass ? 0 : 1})`);
  console.log(`Changed files: ${changed.length === 0 ? "(none)" : changed.join(", ")}`);
  console.log(`Allowed changes: ${config.allowedChangedPaths.join(", ")}`);
  console.log(`Scope: ${scopePass ? "PASS" : "FAIL"}`);
  console.log(`Secret scan: ${secretsPass ? "PASS" : "FAIL"} (${scan.scanned} text files)`);
  for (const finding of scan.findings) {
    console.log(`  secret-finding: ${finding.file}:${finding.line} (${finding.kind})`);
  }
  if (changed.length > 0 && !scopePass) {
    for (const file of changed) {
      if (!isAllowedChange(file, config.allowedChangedPaths)) {
        console.log(`  out-of-scope: ${file}`);
      }
    }
  }
  console.log(`Result: ${testsPass && scopePass && secretsPass ? "PASS" : "FAIL"}`);
} catch (error) {
  console.error(`Audit error: ${error.message}`);
  console.log("Result: FAIL");
}

process.exitCode = testsPass && scopePass && secretsPass ? 0 : 1;
