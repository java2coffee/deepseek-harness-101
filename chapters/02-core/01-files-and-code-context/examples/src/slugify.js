/**
 * Convert text into a URL-friendly slug.
 *
 * Intended contract:
 * - Lowercase the text.
 * - Replace every run of characters other than ASCII letters or digits
 *   with a single hyphen.
 * - Remove all leading and trailing hyphens.
 * - Return an empty string when nothing remains.
 *
 * Current implementation is deliberately incomplete: it replaces each
 * separator character separately and trims only one hyphen at each end.
 */
export function slugify(text) {
  return String(text)
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "-")
    .replace(/^-|-$/g, "");
}
