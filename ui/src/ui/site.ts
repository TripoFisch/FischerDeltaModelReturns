// What the review page and the model editor share with the map (#131): the
// region a page shows (?region=, or the deployment's first, as App.svelte),
// where its published files are, and the on-screen words. Display only.

import text from "../../../text/en.json";

export const params = new URLSearchParams(location.search);
export const region = params.get("region") ?? "sf-bay-delta";

/** A published file of this region: data/<region>/<path>. */
export const data = (path: string) => new URL(`data/${region}/${path}`, location.href).href;

/** A file the app itself carries (ui/public): blocks.json, validation.json, references.html. */
export const own = (path: string) => new URL(path, location.href).href;

export async function json<T>(url: string): Promise<T | null> {
  try {
    const r = await fetch(url, { cache: "no-store" });
    return r.ok ? ((await r.json()) as T) : null;
  } catch {
    return null;
  }
}

const words = text as Record<string, string>;
/** An on-screen word by key, with {name} filled in. */
export function t(key: string, fill: Record<string, string | number> = {}): string {
  let s = words[key] ?? key;
  for (const [k, v] of Object.entries(fill)) s = s.replaceAll(`{${k}}`, String(v));
  return s;
}

/** A link to the same page for another region. */
export const regionLink = (id: string) => {
  const q = new URLSearchParams(location.search);
  q.set("region", id);
  return `${location.pathname}?${q}`;
};

/** A reference key's link on the references page (ref:<key>), or a repository path as it is. */
export function sourceLink(s: string): { label: string; href: string | null } {
  if (s.startsWith("ref:")) return { label: s.slice(4), href: own(`references.html#${s.slice(4)}`) };
  if (s.startsWith("boundary:")) return { label: s, href: null };
  return { label: s, href: `https://github.com/TripoFisch/FischerDeltaModelReturns/blob/main/${s}` };
}

export interface ModelVersion {
  code: string;
  region: string;
  calibration: string;
}
