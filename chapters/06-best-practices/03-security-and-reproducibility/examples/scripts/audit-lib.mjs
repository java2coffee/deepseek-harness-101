const SECRET_RULES = [
  {
    kind: "private-key",
    pattern: /-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----/,
  },
  {
    kind: "github-token",
    pattern: /\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b/,
  },
  {
    kind: "openai-like-key",
    pattern: /\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b/,
  },
  {
    kind: "aws-access-key",
    pattern: /\bAKIA[0-9A-Z]{16}\b/,
  },
  {
    kind: "slack-token",
    pattern: /\bxox[baprs]-[A-Za-z0-9-]{10,}\b/,
  },
  {
    kind: "bearer-token",
    pattern: /\bAuthorization\s*:\s*Bearer\s+([A-Za-z0-9._~+/-]{20,}=*)/i,
  },
  {
    kind: "credential-assignment",
    pattern:
      /\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|secret[_-]?key|password|cookie)\b\s*[:=]\s*["']?([A-Za-z0-9._~+/-]{24,})["']?/i,
  },
];

const PLACEHOLDER_MARKERS = [
  "your",
  "example",
  "placeholder",
  "redacted",
  "changeme",
  "replace",
  "dummy",
  "xxxx",
  "{{",
  "}}",
  "$",
  "<",
  ">",
  "...",
];

export function looksLikePlaceholder(value) {
  const lowered = String(value).toLowerCase();
  return (
    PLACEHOLDER_MARKERS.some((marker) => lowered.includes(marker)) ||
    new Set(lowered).size < 4
  );
}

export function scanText(text) {
  const findings = [];
  for (const rule of SECRET_RULES) {
    const flags = rule.pattern.flags.includes("g")
      ? rule.pattern.flags
      : `${rule.pattern.flags}g`;
    const pattern = new RegExp(rule.pattern.source, flags);
    for (const match of text.matchAll(pattern)) {
      const captured = match[1] ?? match[0];
      if (looksLikePlaceholder(captured)) continue;
      findings.push({
        kind: rule.kind,
        line: text.slice(0, match.index).split("\n").length,
      });
    }
  }
  return findings;
}

export function normalizeRepoPath(value) {
  const normalized = String(value)
    .replaceAll("\\", "/")
    .replace(/^\.\//, "");
  if (normalized.endsWith("/")) {
    return `${normalized.replace(/\/+$/, "")}/`;
  }
  return normalized.replace(/\/+$/, "");
}

export function isAllowedChange(file, allowedChangedPaths) {
  const normalized = normalizeRepoPath(file);
  return allowedChangedPaths.some((entry) => {
    const allowed = normalizeRepoPath(entry);
    return allowed.endsWith("/")
      ? normalized.startsWith(allowed)
      : normalized === allowed;
  });
}

export function readAuditConfig(text) {
  const parsed = JSON.parse(text);
  if (
    !parsed ||
    typeof parsed !== "object" ||
    !Array.isArray(parsed.allowedChangedPaths) ||
    parsed.allowedChangedPaths.some((entry) => typeof entry !== "string")
  ) {
    throw new Error("audit.config.json must contain a string array allowedChangedPaths");
  }
  return {
    allowedChangedPaths: parsed.allowedChangedPaths.map(normalizeRepoPath),
  };
}
