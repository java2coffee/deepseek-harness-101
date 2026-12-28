import { summarizeLedger } from "./ledger.js";

function formatMoney(cents) {
  const sign = cents < 0 ? "-" : "";
  const absolute = Math.abs(cents);
  const dollars = Math.floor(absolute / 100).toLocaleString("en-US");
  const fraction = String(absolute % 100).padStart(2, "0");
  return `${sign}$${dollars}.${fraction}`;
}

export function renderMonthlyReport(entries) {
  return Object.entries(summarizeLedger(entries)).map(
    ([category, cents]) => `${category}: ${formatMoney(cents)}`,
  );
}
