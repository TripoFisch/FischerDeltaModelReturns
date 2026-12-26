import stations from "./stations.json" with { type: "json" };
import type { Forecasts, Row } from "./data";

export interface GaugeForecast {
  issued: string;
  valid: string[];
  datum: string;
  stations: {site: string; level_m: number[]}[];
}

export interface Measurement {
  title: string;
  note: string;
  summary: string;
  unit: string;
  digits: number;
  group: "map" | "forecast" | "rival" | "context";
  model?: string;
  reference?: string;
  rows: {site:string; name:string; area:string; n:number; error:number; other?:number}[];
}

export interface RegionalReport {
  date: string;
  driver: string;
  grid: {label:string; value:string; support:string}[];
  metrics: Measurement[];
  limits: string[];
  comparison: string;
  change: string;
}

export interface RegionScore {
  report?: RegionalReport;
  id: string;
  slug: string;
  name: string;
  topic: string;
  headline: string;
  observed: string;
  rival: string;
  comparison: string;
  change: string;
  history: { title: string; steps: { name: string; value: string; delta: string }[] }[];
  context: string;
  limit: string;
  links: [string, string][];
}
export interface ScoreFile { release: string; regions: RegionScore[] }
export interface LevelCheck {
  site: string;
  level_readings?: number;
  level_rmse_m?: number;
  level_bias_m?: number;
  SSCOFS?: { readings: number; rmse_tide_m: number; ours_rmse_tide_m: number };
}
export interface RunChecks {
  region?: string;
  release?: string;
  cycle?: string;
  reaches?: { id?: string; gauge_forecast?: GaugeForecast; station_checks?: LevelCheck[]; assumptions?: {input?: string; how?: string}[] }[];
}

// Only the verified tidal boundaries in the 2.1.1 region files. The Venice
// sites are also tagged held_out in [[stations]], but they set the sea levels.
const inputs: Record<string, string[]> = stations.inputs;
const names: Record<string, string> = stations.names;

export const cm = (metres?: number) => Number.isFinite(metres) ? `${(metres! * 100).toFixed(1)} cm` : "N/A";

export function levelChecks(run: RunChecks | null, region: string) {
  if (!run || run.region !== region || !Array.isArray(run.reaches)) return [];
  const seen = new Set<string>();
  return run.reaches.flatMap(reach => reach.station_checks ?? []).flatMap(s => {
    // Some channels publish both salinity and stage checks or repeat a gauge.
    if (!s.site || seen.has(s.site) || !(s.level_readings! > 100) ||
        !Number.isFinite(s.level_rmse_m) || s.level_rmse_m! < 0) return [];
    seen.add(s.site);
    const other = s.SSCOFS;
    const comparison = region === stations.sscofs && other && other.readings >= 100 &&
      Number.isFinite(other.ours_rmse_tide_m) && Number.isFinite(other.rmse_tide_m) &&
      Math.min(other.ours_rmse_tide_m,other.rmse_tide_m) >= 0 ? other : null;
    return [{ site: s.site, name: names[s.site] ?? s.site.replaceAll(".", " ").replace(/^./, c=>c.toUpperCase()),
      count: s.level_readings!, error: s.level_rmse_m!, offset: s.level_bias_m,
      input: inputs[region]?.includes(s.site) ?? false, comparison }];
  }).sort((a,b) => Number(a.input) - Number(b.input) || b.error - a.error);
}

// ISPRA discharge is calculated from precipitation in the adapter, including
// past discharge. A comparison with this series cannot score a field forecast.
export function measuredRows(f: Forecasts, data: Row[]) {
  return data.filter(r => {
    const point = f.points[r.point];
    return point && !(point.source === "ispra" && point.parameter === "discharge") &&
      r.n > 0 && Number.isFinite(r.rmse) && r.rmse! >= 0;
  });
}

// Rows group predictions by UTC issue and target dates. A difference of one
// calendar date does not imply 24 hours of lead. Use complete target dates.
export function nextDay(f: Forecasts, data: Row[], run?: RunChecks | null, kind = "live") {
  const end = new Date(f.generated*1000);
  if (!Number.isFinite(end.getTime())) return [];
  const today = end.toISOString().slice(0,10);
  // Only describe the current run when it explicitly declares this policy
  // at the same gauge. Earlier issues in the archive can use other settings.
  const held = new Set(run && run.region === f.region && Array.isArray(run.reaches) ?
    run.reaches.flatMap(reach => reach.assumptions ?? [])
      .filter(a => a.how?.startsWith("held at its last value")).map(a => a.input) : []);
  const groups = new Map<string, Row[]>();
  for (const r of measuredRows(f,data)) {
    if (r.kind !== kind || r.lead_days !== 1 || r.target_day >= today ||
        Date.parse(r.target_day) - Date.parse(r.issue_day) !== 86400000) continue;
    const key = f.points[r.point].parameter;
    const rows = groups.get(key) ?? [];
    rows.push(r);
    groups.set(key,rows);
  }
  return [...groups].map(([parameter,group]) => {
    const matched = group.filter(r => r.n === r.persistence_n &&
      Number.isFinite(r.persistence_rmse) && r.persistence_rmse! >= 0);
    // Keep all measured days for the error. Count comparisons only where the
    // no-change estimate and the model covered exactly the same observations.
    const sorted = group.map(r => r.rmse!).sort((a,b)=>a-b);
    const i = Math.floor(sorted.length/2);
    const dates = new Set(group.map(r => r.target_day));
    const points = [...new Set(group.map(r => r.point))].map(id => f.points[id]);
    const names = points.map(p => p.name || p.site).sort();
    const heldFlow = parameter === "discharge" && points.every(p =>
      held.has([p.source, p.site, "discharge (main)"].join(" ")));
    return { parameter, count: group.length, days: dates.size,
      stations: points.length, names, heldFlow,
      error: sorted.length%2 ? sorted[i] : (sorted[i-1]+sorted[i])/2,
      compared: matched.length, wins: matched.filter(r=>r.rmse! < r.persistence_rmse!).length,
      ties: matched.filter(r=>r.rmse === r.persistence_rmse).length };
  });
}

export function regionScore(file: ScoreFile | null, region: string, release: string) {
  if (!file || file.release !== release || !Array.isArray(file.regions)) return null;
  const card = file.regions.find(r => r?.id === region);
  if (!card || !Array.isArray(card.history) || !Array.isArray(card.links) ||
      !card.history.every(h => Array.isArray(h.steps) && h.steps.length > 1)) return null;
  return card;
}

// Suppress expired or malformed point forecasts, including a future issue.
export function activeLeads(f: GaugeForecast | undefined, now: number) {
  if (!f || f.datum !== "NAVD" || !Array.isArray(f.stations) || !Array.isArray(f.valid)) return [];
  const issued = Date.parse(f.issued);
  if (!Number.isFinite(issued) || issued > now) return [];
  return f.valid.slice(0,3).flatMap((stamp, i) => {
    const valid = Date.parse(stamp);
    return valid > now && valid - issued === (i + 1) * 3600000 ? [{i,valid}] : [];
  });
}
