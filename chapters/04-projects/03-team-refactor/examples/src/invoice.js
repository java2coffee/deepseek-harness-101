function formatInvoiceMoney(cents) {
  const negative = cents < 0;
  const absolute = Math.abs(cents);
  const dollars = Math.floor(absolute / 100).toLocaleString("en-US");
  const fraction = String(absolute % 100).padStart(2, "0");
  return `${negative ? "-" : ""}$${dollars}.${fraction}`;
}

export function invoiceTotalCents(lines) {
  return lines.reduce((sum, line) => sum + line.amount * line.quantity, 0);
}

export function renderInvoice(lines) {
  return lines.map(
    (line) => `${line.description} x${line.quantity}: ${formatInvoiceMoney(line.amount * line.quantity)}`,
  );
}

export function renderInvoiceTotal(lines) {
  return `Total: ${formatInvoiceMoney(invoiceTotalCents(lines))}`;
}
