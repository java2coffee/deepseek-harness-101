export function summarizeLedger(entries) {
  return entries.reduce((totals, entry) => {
    const amount = entry.amount;
    if (typeof amount !== "number" || !Number.isFinite(amount)) {
      return totals;
    }
    const category = entry.category ?? "uncategorized";
    totals[category] = (totals[category] ?? 0) + amount;
    return totals;
  }, {});
}

export function formatCents(cents) {
  const sign = cents < 0 ? "-" : "";
  const absolute = Math.abs(cents);
  const dollars = Math.floor(absolute / 100);
  const fraction = String(absolute % 100).padStart(2, "0");
  return `${sign}$${dollars}.${fraction}`;
}
