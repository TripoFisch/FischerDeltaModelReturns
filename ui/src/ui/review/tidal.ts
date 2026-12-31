import stations from "./stations.json" with { type: "json" };
/** Separate, clock-checked archive of published tidal-network fields. */
export const descriptions: Record<string, { provider: string; text: string; sectionDatum?: string }> = stations.tidal;
export const tidalRegions = new Set(Object.keys(descriptions));
export type Lead = "short" | "medium" | "long" | "next_day" | "recovered";
export interface TidalDay {
  day: number;
  partial: boolean;
  first_issue: number;
  last_issue: number;
  first_target: number;
  last_target: number;
  n: number;
  bias: number;
  rmse: number;
}
export interface TidalBand {
  n: number;
  daily?: TidalDay[];
  days: number;
  rmse: number;
  versions: {
    version: { release?: string; code?: string; region?: string; calibration?: string };
    first: number;
    last: number;
    n: number;
    rmse: number;
  }[];
  latest: {
    target: number;
    forecast: number;
    reading: number;
    published: number;
    proof: "receipt" | "current" | "recovered";
    cycle: string;
  };
}
interface Station {
  name: string;
  site: string;
  measure: "flow" | "level" | "change";
  role: "regional" | "boundary" | "independent";
  section?: number | null;
  datum?: string | null;
  scores: Record<Lead, TidalBand | null>;
  last_reading?: number | null;
  provider_last?: number | null;
}
/** A non-independent section and a distant proxy both use the legacy regional role. */
export function gaugeRole(s: Station): string {
  if (s.section != null) {
    if (s.role === "regional") return "Gauge section · no independent holdout";
    if (s.role === "independent") return "Independent gauge section";
  }
  return s.role === "regional" ? "Regional proxy" : s.role === "boundary" ? "Model boundary" : "Independent";
}

export interface TidalReport {
  schema: number;
  generated: number;
  region: string;
  window_days: number;
  stations: Station[];
}

/** A station listing is evidence of a delay. It cannot fill a score. */
export function gaugeGap(s: Station, now: number): string | null {
  const t = s.provider_last;
  if (typeof t !== "number" || !Number.isInteger(t) || t <= 0 ||
      !Number.isFinite(now) || now - t <= 2 * 86400 || (s.last_reading ?? 0) > t) return null;
  const stamp = new Date(t * 1000);
  if (!Number.isFinite(stamp.getTime())) return null;
  return s.name + " · The latest radar reading listed by IOC is " +
    stamp.toISOString().slice(0,16).replace("T"," ") + " UTC. Missing readings are left unscored.";
}

function validDays(b: TidalBand, key: Lead, now: number): boolean {
  const days = b.daily;
  if (days === undefined) return true; // Earlier reports only saved the total.
  if (!Array.isArray(days) || key === "recovered" || days.length !== b.days) return false;
  let total = 0;
  for (const [i, d] of days.entries()) {
    if (!d || !Number.isInteger(d.n) || d.n <= 0 || d.day % 86400 !== 0 ||
        (i > 0 && d.day >= days[i - 1].day) || typeof d.partial !== "boolean" ||
        ![d.first_issue, d.last_issue, d.first_target, d.last_target, d.bias, d.rmse].every(Number.isFinite) ||
        d.rmse < 0 || Math.abs(d.bias) > d.rmse + 0.001 || d.first_issue > d.last_issue ||
        d.first_issue >= d.first_target || d.last_issue >= d.last_target ||
        d.first_target < d.day || d.last_target >= d.day + 86400 ||
        d.last_target > now || d.first_target > d.last_target) return false;
    total += d.n;
  }
  return total === b.n;
}

export function validTidal(file: TidalReport | null, region: string): file is TidalReport {
  const datum = descriptions[region]?.sectionDatum;
  return !!file && file.schema === 1 && file.region === region && tidalRegions.has(region) && Number.isFinite(file.generated)
    && Array.isArray(file.stations) && file.stations.length > 0 && file.stations.every(s => s?.name && s.scores &&
      (datum ? s.measure === "level" && s.datum === datum && s.section != null &&
        Number.isInteger(s.section) && s.section >= 0 : s.section == null) &&
      (["short","medium","long","next_day","recovered"] as Lead[]).every(key => {
        const b = s.scores[key];
        if (b === null) return true;
        const x = b?.latest;
        return b?.n > 0 && Array.isArray(b.versions) && b.versions.every(item=>item?.version && Number.isFinite(item.rmse) && Number.isFinite(item.first) && Number.isFinite(item.last)) && b.rmse >= 0 && Number.isFinite(b.rmse) && !!x &&
          [x.forecast,x.reading,x.published,x.target].every(Number.isFinite)
          && x.published < x.target && x.target <= file.generated && validDays(b, key, file.generated)
          && (datum ? key !== "recovered" && x.proof === "receipt" :
            key === "recovered" ? x.proof === "recovered" : x.proof === "receipt" || x.proof === "current");
      }));
}
