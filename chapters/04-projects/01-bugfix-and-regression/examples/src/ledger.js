export function summarizeLedger(entries) {
  const [first, ...rest] = entries;
  const totals = { [first.category ?? "uncategorized"]: first.amount };
  for (const entry of rest) {
    const category = entry.category ?? "uncategorized";
    totals[category] = (totals[category] ?? 0) + entry.amount;
  }
  return totals;
}

export function formatCents(cents) {
  const sign = cents < 0 ? "-" : "";
  const absolute = Math.abs(cents);
  const dollars = Math.floor(absolute / 100);
  const fraction = String(absolute % 100).padStart(2, "0");
  return `${sign}$${dollars}.${fraction}`;
}
