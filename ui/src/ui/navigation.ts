/** Infer a regional deployment from the resolved app root, also for index.html URLs. */
export function regionAtRoot(ids: string[], root: string, explicit: string | null, fallback = "sf-bay-delta"): string {
  if (explicit) return explicit;
  const segment = new URL(root).pathname.split("/").filter(Boolean).at(-1);
  return ids.find(id => id === segment) ?? ids.find(id => id.endsWith(`-${segment}`)) ?? fallback;
}
