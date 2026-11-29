// What the validation page and the model editor share with the map (#131):
// the region a page shows, where the app's and the region's published files
// are, and the on-screen words. Display only.
//
// Each page lives in its own folder beside the map (`validation/`,
// `editor/`), so a region's pages are /sturgeon/<region>/validation/ and
// /sturgeon/<region>/editor/. The page's <meta name="fdmr-root"> says where
// the app's root is from there.

import text from "../../../text/en.json";

export const params = new URLSearchParams(location.search);
const rootMeta = document.querySelector('meta[name="fdmr-root"]')?.getAttribute("content") ?? "./";
/** The app's root folder: where index.html, blocks.json and data/ are. */
export const ROOT = new URL(rootMeta, location.href).href;

/** The page's own folder name and the path segment before it: /sturgeon/<segment>/<page>/. */
function pathSegment(): string | null {
  const parts = location.pathname.split("/").filter(Boolean);
  const depth = rootMeta.split("/").filter((p) => p === "..").length;
  return parts.length > depth ? parts[parts.length - 1 - depth] : null;
}

/** The region shown: ?region=, else the one the deployment's path names (settleRegion), else the first. */
export let region = params.get("region") ?? "sf-bay-delta";

/** Settle the region from the path where the address gives none: the segment
 * before the page is a region's id, or the end of one (bay-delta for sf-bay-delta). */
export function settleRegion(ids: string[]): string {
  if (params.get("region")) return region;
  const seg = pathSegment();
  const hit = seg ? ids.find((id) => id === seg) ?? ids.find((id) => id.endsWith(`-${seg}`)) : undefined;
  if (hit) region = hit;
  return region;
}

/** A published file of this region: data/<region>/<path>. */
export const data = (path: string) => new URL(`data/${region}/${path}`, ROOT).href;

/** A file the app itself carries (ui/public, or region-data/): blocks.json, validation.json, references.html. */
export const own = (path: string) => new URL(path, ROOT).href;

/** Another of the app's pages, for this region. */
export const page = (path: string) => `${new URL(path, ROOT).href}?region=${encodeURIComponent(region)}`;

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

/** The same page for another region. */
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
