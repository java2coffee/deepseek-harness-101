export function summarizeChange(change) {
  const text = String(change ?? "").trim();
  return text.length === 0 ? "No user-visible change." : text;
}

export function formatReleaseNote(version, change) {
  const label = String(version ?? "").trim() || "unreleased";
  return `v${label}: ${summarizeChange(change)}`;
}
