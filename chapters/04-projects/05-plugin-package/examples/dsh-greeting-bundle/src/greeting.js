export const DEFAULT_GREETING = "Hello";

export function formatGreeting(name, greeting = DEFAULT_GREETING) {
  const cleanedName = String(name ?? "").trim();
  const cleanedGreeting = String(greeting ?? "").trim();
  if (cleanedName === "") {
    throw new Error("name must not be empty");
  }
  if (cleanedGreeting === "") {
    throw new Error("greeting must not be empty");
  }
  return `${cleanedGreeting}, ${cleanedName}!`;
}
