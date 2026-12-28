#!/usr/bin/env node
/** Read-only project audit used by the DSH-404 Schedule example. */
import { spawnSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const required = ["README.md", "package.json", "src/format.js", "test/format.test.js"];
const textExtensions = new Set([".js", ".mjs", ".json", ".md", ".yml", ".yaml", ".txt"]);
const ignoredDirectories = new Set(["node_modules", ".git"]);
const SELF = path.join("scripts", "audit.mjs");

function walk(directory) {
  const files = [];
  for (const entry of readdirSync(directory, { withFileTypes: true })) {
    if (ignoredDirectories.has(entry.name)) continue;
    const full = path.join(directory, entry.name);
    if (entry.isDirectory()) files.push(...walk(full));
    else if (entry.isFile()) files.push(full);
  }
  return files;
}

const files = walk(root);
const requiredFiles = required.map((relativePath) => ({
  path: relativePath,
  exists: existsSync(path.join(root, relativePath)) && statSync(path.join(root, relativePath)).isFile(),
}));

const markers = [];
for (const file of files) {
  if (!textExtensions.has(path.extname(file))) continue;
  const relativePath = path.relative(root, file).split(path.sep).join("/");
  if (relativePath === SELF) continue;
  const lines = readFileSync(file, "utf8").split("\n");
  lines.forEach((line, index) => {
    const match = /\b(TODO|FIXME)\b/.exec(line);
    if (match) {
      markers.push({
        file: relativePath,
        line: index + 1,
        marker: match[1],
        excerpt: line.trim().slice(0, 120),
      });
    }
  });
}

const tests = spawnSync(process.execPath, ["--test", "--test-reporter=tap"], {
  cwd: root,
  encoding: "utf8",
});
const output = `${tests.stdout ?? ""}\n${tests.stderr ?? ""}`;
const count = (label) => {
  const match = output.match(new RegExp(`^# ${label} (\\d+)$`, "m"));
  return match ? Number(match[1]) : null;
};

const report = {
  project: JSON.parse(readFileSync(path.join(root, "package.json"), "utf8")).name,
  readOnly: true,
  generatedAt: new Date().toISOString(),
  requiredFiles,
  todoMarkers: { count: markers.length, items: markers },
  tests: {
    command: "node --test --test-reporter=tap",
    exitCode: tests.status,
    tests: count("tests"),
    passed: count("pass"),
    failed: count("fail"),
  },
};

console.log(JSON.stringify(report, null, 2));
