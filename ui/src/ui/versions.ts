// Which model version a page shows (#172; docs/format.md, "Model versions").
// A cycle may publish several versions of its water side by side: the
// region's default at the cycle's own paths, each other one as a whole cycle
// in versions/<id>/. Its index.json lists them (`versions`). The choice is
// the address's ?version=, else the one this browser remembers for the
// region, else the region's default; a version this cycle does not publish
// falls back to the default, and the page says so. Display only, with types
// its only imports, so Node's test runner reads it as it is (versions.test.ts).

import type { ModelVersionEntry, Versions } from "../compute-interface/format";

export type { ModelVersionEntry, Versions };

/** A missing layer in an older or partial run must remain visible to the reader. */
export function deltaQuality(fields: string[]): string {
  const temperature = fields.includes("temperature");
  const mud = fields.includes("ssc");
  if (temperature && mud) return "Experimental temperature and suspended sediment";
  if (temperature) return "Experimental temperature · Sediment unavailable";
  if (mud) return "Experimental suspended sediment · Temperature unavailable";
  return "Temperature and sediment unavailable";
}

/** The key a browser keeps a region's chosen version under. */
export const versionKey = (region: string) => `fdmr-version-${region}`;

/** A version's id as an address or a setting may give it: anything else is ignored. */
const ID = /^[a-z0-9][a-z0-9-]{0,31}$/;

export interface Choice {
  /** The version shown; null where the cycle names no versions (one only). */
  entry: ModelVersionEntry | null;
  /** The id asked for (address or remembered) that this cycle does not publish, shown the default instead. */
  missing: string | null;
}

/** The version to show (module comment). */
export function chooseVersion(versions: Versions | undefined | null, asked: string | null, remembered: string | null): Choice {
  if (!versions?.list?.length) return { entry: null, missing: null };
  const fallback = versions.list.find((v) => v.id === versions.default) ?? versions.list[0];
  const want = [asked, remembered].find((x) => x && ID.test(x)) ?? null;
  if (!want) return { entry: fallback, missing: null };
  const hit = versions.list.find((v) => v.id === want);
  return hit ? { entry: hit, missing: null } : { entry: fallback, missing: want };
}

/** A version's cycle folder, from the cycle's own (no trailing slash either side). */
export function versionFolder(cycle: string, entry: ModelVersionEntry | null): string {
  const path = (entry?.path ?? "").replace(/^\/+|\/+$/g, "");
  if (!path || path.split("/").some((p) => p === ".." || p === ".")) return cycle;
  return `${cycle.replace(/\/+$/, "")}/${path}`;
}

/** What a version publishes from its own model, reach by reach, as words:
 * "delta: flow, level, salinity". `reach` and `field` give a reach's or a
 * field's shown name; a field named "" is left out, and one name is said once
 * (flow at either end of a channel is "flow"). */
export function ownLayers(entry: ModelVersionEntry, reach: (id: string) => string = (k) => k, field: (id: string) => string = (k) => k): string {
  return entry.own.map((r) => `${reach(r)}: ${[...new Set((entry.layers[r] ?? []).map(field).filter(Boolean))].join(", ")}`).join("; ");
}

/** The ledger's kind of cycle for a version (fdmr_runner.ledger): the default's
 * forecasts are kept as `live`, another version's as `live:<id>`. */
export const ledgerKind = (versions: Versions | null | undefined, id: string) =>
  !versions || id === versions.default ? "live" : versions.list.find((v) => v.id === id)?.ledger_kind ?? `live:${id}`;

/** The version a ledger kind is, where it is one: `live:<id>` is that version, `live` the default. */
export function kindVersion(versions: Versions | null | undefined, kind: string): ModelVersionEntry | null {
  if (!versions) return null;
  return versions.list.find((v) => ledgerKind(versions, v.id) === kind) ?? null;
}

// Archive identity is stable for head-to-head scoring. The public map
// always opens the solver folder directly, even for old DSM2 bookmarks.
export const solverOnly = (region: string) => region === "sf-bay-delta";
export const mapFolder = (region: string) => solverOnly(region) ? "current/versions/ours" : "current";
export const forecastKind = (region: string) => solverOnly(region) ? "live:ours" : "live";

export function requireSolver(region: string, index: { version?: string; reaches: { id: string; flow_source?: string }[] }) {
  if (!solverOnly(region)) return;
  const delta = index.reaches.find(r => r.id === "delta");
  if (index.version !== "ours" || !delta?.flow_source?.startsWith("our Saint-Venant solver")) {
    throw new Error("The Sturgeon Delta run is unavailable. DSM2 is reserved for the scorecard.");
  }
}

/** The overlay belongs to the loaded run. Delta is shared as a reach name
 * between the public Sturgeon solution and its archived DSM2 reference. */
export function stationModelLabel(region: string, reach: string | undefined, labels: Record<string, string>) {
  if (!reach) return labels.station_no_model;
  if (reach === "delta" && solverOnly(region)) return labels.model_delta_solver;
  return labels[`model_${reach}`] ?? labels.model_here;
}
