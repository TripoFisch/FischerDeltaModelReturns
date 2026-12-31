// The review page's numbers (#131): drawing only. The runner scores every
// day's forecast of every later day each night (validation/forecasts.json,
// fdmr_runner.ledger.forecast_days); this reads them into rows and gathers
// them by point, by issue and target day, and by lead.

import type { ModelVersion } from "../site";

export interface Point {
  role?: "independent" | "regional" | "boundary" | "section";
  section?: number;
  reach: string;
  source: string;
  site: string;
  parameter: string;
  name: string;
}

export interface Forecasts {
  generated: number;
  window_days: number;
  region: string;
  points: Point[];
  columns: string[];
  rows: (string | number | null)[][];
  /** Which model made each issue day's forecasts: day -> kind -> versions. */
  versions?: Record<string, Record<string, ModelVersion[]>>;
}

export interface Row {
  point: number;
  kind: string;
  issue_day: string;
  target_day: string;
  lead_days: number;
  n: number;
  bias: number | null;
  rmse: number | null;
  crmse: number | null;
  correlation: number | null;
  nse: number | null;
  willmott: number | null;
  persistence_n: number;
  persistence_rmse: number | null;
  skill_vs_persistence: number | null;
  source_n?: number;
  source_bias?: number | null;
  source_rmse?: number | null;
  skill_vs_source?: number | null;
}

export function rows(f: Forecasts): Row[] {
  return f.rows.map((r) => Object.fromEntries(f.columns.map((c, i) => [c, r[i]])) as unknown as Row);
}

/** What a cell shows. Skill (1 - RMSE / a baseline's RMSE on the same pairs) against
 * persistence or the source model; or the error itself (bias, RMSE). */
export type Measure = "skill_vs_persistence" | "skill_vs_source" | "bias" | "rmse";
export const MEASURES: Measure[] = ["skill_vs_persistence", "skill_vs_source", "bias", "rmse"];
export const isSkill = (m: Measure) => m === "skill_vs_persistence" || m === "skill_vs_source";

export const valueOf = (r: Row, m: Measure): number | null => {
  const v = r[m];
  return typeof v === "number" && Number.isFinite(v) ? v : null;
};

export function median(xs: number[]): number | null {
  if (!xs.length) return null;
  const s = [...xs].sort((a, b) => a - b);
  const k = s.length >> 1;
  return s.length % 2 ? s[k] : (s[k - 1] + s[k]) / 2;
}

/** Every day in the window, oldest first: issue and target days together. */
export function dayAxis(rs: Row[]): string[] {
  return [...new Set(rs.flatMap((r) => [r.issue_day, r.target_day]))].sort();
}

export interface Cell {
  issue: string;
  target: string;
  lead: number;
  value: number | null;
  /** How many points' scores went into it (1 for one point). */
  points: number;
  pairs: number;
  model_rmse: number | null;
  baseline_rmse: number | null;
}

// The archive stores model error on all readings, but computes skill on
// the intersection with each comparator. Keep a valid partial skill without
// putting the all-reading error beside the error on a smaller sample.
function summarize(rows: Row[], measure: Measure) {
  const source = measure === "skill_vs_source";
  const skill = isSkill(measure);
  const values: number[] = [], models: number[] = [], baselines: number[] = [];
  const days = new Set<string>();
  let pairs = 0;
  for (const row of rows) {
    const score = valueOf(row, measure);
    if (score === null) continue;
    const count = (source ? row.source_n : row.persistence_n) ?? 0;
    const reference = source ? row.source_rmse : row.persistence_rmse;
    if (skill && (!Number.isInteger(count) || count <= 0 || count > row.n)) continue;
    values.push(score);
    pairs += skill ? count : row.n;
    days.add(row.issue_day);
    if (row.rmse !== null && Number.isFinite(row.rmse) && (!skill || count === row.n))
      models.push(row.rmse);
    if (count === row.n && typeof reference === "number" && Number.isFinite(reference))
      baselines.push(reference);
  }
  // Each bar describes the same stations as the score. Do not infer missing
  // errors by inverting a rounded skill, or let unscored stations into a bar.
  return {
    value: median(values), pairs, points: values.length, days: days.size,
    model_rmse: models.length === values.length ? median(models) : null,
    baseline_rmse: baselines.length === values.length ? median(baselines) : null,
  };
}

/** Cells by issue and target date. The score is the median across eligible stations. */
export function cells(rs: Row[], m: Measure): Map<string, Cell> {
  const by = new Map<string, Row[]>();
  for (const r of rs) {
    const k = r.issue_day + "|" + r.target_day;
    (by.get(k) ?? by.set(k, []).get(k)!).push(r);
  }
  const out = new Map<string, Cell>();
  for (const [k, g] of by) {
    out.set(k, {
      issue: g[0].issue_day,
      target: g[0].target_day,
      lead: g[0].lead_days,
      ...summarize(g, m),
    });
  }
  return out;
}

export interface LeadStat {
  lead: number;
  value: number | null;
  model_rmse: number | null;
  baseline_rmse: number | null;
  days: number;
}

/** Group the same eligible rows by lead for the curves. */
export function byLead(rs: Row[], m: Measure): LeadStat[] {
  const by = new Map<number, Row[]>();
  for (const row of rs) {
    const lead = row.lead_days;
    (by.get(lead) ?? by.set(lead, []).get(lead)!).push(row);
  }
  return [...by.keys()].sort((a, b) => a - b).map(lead => ({
    lead, ...summarize(by.get(lead)!, m),
  }));
}


/** The scale a measure's colours span: skill from -1 to 1; bias symmetric about 0; RMSE from 0. */
export function span(rs: Row[], m: Measure): [number, number] {
  if (isSkill(m)) return [-1, 1];
  const abs = rs.map((r) => valueOf(r, m)).filter((v): v is number => v !== null).map(Math.abs).sort((a, b) => a - b);
  const p90 = abs.length ? abs[Math.min(abs.length - 1, Math.floor(abs.length * 0.9))] : 1;
  return m === "bias" ? [-p90 || -1, p90 || 1] : [0, p90 || 1];
}

// Teal where the forecast beats its baseline, cadmium where it loses: the
// palette's tertiary teal and accent, apart for the common colour-vision
// deficiencies; the middle a pale neutral, so no skill reads as no colour.
const DIVERGING: [number, string][] = [[-1, "#a63108"], [-0.5, "#e8875a"], [0, "#e3e8eb"], [0.5, "#6fb3bb"], [1, "#1f6a73"]];
const SEQUENTIAL: [number, string][] = [[0, "#f2f6f8"], [0.5, "#c9b2a0"], [1, "#7a3d1d"]];

const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
function along(stops: [number, string][], x: number): string {
  if (x <= stops[0][0]) return stops[0][1];
  for (let i = 1; i < stops.length; i++) {
    if (x <= stops[i][0]) {
      const [x0, c0] = stops[i - 1], [x1, c1] = stops[i];
      const f = (x - x0) / (x1 - x0), a = hex(c0), b = hex(c1);
      return `rgb(${a.map((v, k) => Math.round(v + (b[k] - v) * f)).join(",")})`;
    }
  }
  return stops[stops.length - 1][1];
}

/** A value's colour on a measure's scale. Bias: too high and too low on either side (cadmium is the model too high). */
export function colour(v: number | null, m: Measure, [lo, hi]: [number, number]): string {
  if (v === null) return "transparent";
  if (isSkill(m)) return along(DIVERGING, Math.max(-1, Math.min(1, v)));
  if (m === "bias") return along(DIVERGING, -Math.max(-1, Math.min(1, v / hi)));
  return along(SEQUENTIAL, Math.max(0, Math.min(1, (v - lo) / (hi - lo || 1))));
}

/** Legend stops for a measure: [value, colour]. */
export function legendStops(m: Measure, sp: [number, number]): [number, string][] {
  const xs = isSkill(m) ? [-1, -0.5, 0, 0.5, 1] : m === "bias" ? [sp[0], sp[0] / 2, 0, sp[1] / 2, sp[1]] : [sp[0], (sp[0] + sp[1]) / 2, sp[1]];
  return xs.map((x) => [x, colour(x, m, sp)]);
}

/** The model versions that made forecasts in the window, oldest first, each with its first and last issue day. */
export function versionsSeen(f: Forecasts, kind: string): { v: ModelVersion; from: string; to: string }[] {
  const out: { v: ModelVersion; from: string; to: string }[] = [];
  for (const day of Object.keys(f.versions ?? {}).sort()) {
    for (const v of f.versions![day][kind] ?? []) {
      const seen = out.find((o) => o.v.code === v.code && o.v.region === v.region && o.v.calibration === v.calibration);
      if (seen) seen.to = day;
      else out.push({ v, from: day, to: day });
    }
  }
  return out;
}

// Each scored station hour by hour (validation/series.json, fdmr_runner.ledger.station_series, #146).
interface SeriesForecastFile {
  kind: string;
  issue_day: string;
  cycle: number;
  persistence: number | null;
  values: (number | null)[];
  /** The source model less our forecast. */
  source_less_forecast?: (number | null)[];
}
export interface SeriesFile {
  format: string;
  generated: number;
  window_days: number;
  start: number;
  step: number;
  hours: number;
  leads_h: number[];
  points: (Point & { q: number; measured: (number | null)[]; forecasts: SeriesForecastFile[] })[];
}
/** A time (UTC seconds) and its value, or null where there is none. */
export type Sample = [number, number | null];
export interface SeriesForecast {
  kind: string;
  issue_day: string;
  cycle: number;
  persistence: number | null;
  values: Sample[];
  source: Sample[] | null;
}
export interface StationSeries {
  /** The step its values were kept to, in its units. */
  q: number;
  measured: Sample[];
  forecasts: SeriesForecast[];
}

const samePoint = (a: Point, b: Point) => a.reach === b.reach && a.source === b.source && a.site === b.site && a.parameter === b.parameter;

/** One station's series from the file, in its own units: each list is whole numbers of `q`, given as changes. */
export function stationSeries(f: SeriesFile, p: Point): StationSeries | null {
  const raw = f.points.find((x) => samePoint(x, p));
  if (!raw) return null;
  const added = (xs: (number | null)[]) => {
    let acc = 0;
    return xs.map((d) => (d === null ? null : (acc += d)));
  };
  // Twelve significant digits: no float noise from the multiplication (10.15, not 10.150000000000002).
  const units = (n: number | null) => (n === null ? null : Number((n * raw.q).toPrecision(12)));
  const whole = (xs: (number | null)[]) => added(xs).map(units);
  const at = (cycle: number, vs: (number | null)[]): Sample[] => vs.map((v, i) => [cycle + f.leads_h[i] * 3600, v]);
  const theirs = (x: SeriesForecastFile) => {
    if (!x.source_less_forecast) return null;
    const ours = added(x.values), diff = added(x.source_less_forecast);
    return diff.map((d, i) => (d === null || ours[i] === null ? null : units(ours[i]! + d)));
  };
  return {
    q: raw.q,
    measured: whole(raw.measured).map((v, i) => [f.start + i * f.step, v]),
    forecasts: raw.forecasts.map((x) => ({
      kind: x.kind,
      issue_day: x.issue_day,
      cycle: x.cycle,
      persistence: x.persistence === null ? null : Number((x.persistence * raw.q).toPrecision(12)),
      values: at(x.cycle, whole(x.values)),
      source: x.source_less_forecast ? at(x.cycle, theirs(x)!) : null,
    })),
  };
}

// The experiments (fdmr_runner.experiment): past interventions run with and without.
export interface ExpMeasures { n: number; bias: number; rmse: number; nse: number; correlation: number }
export interface ExpPeriod { days: number; measured_mean: number; model_mean: number; measures?: ExpMeasures }
export interface ExpStation {
  station: string;
  place: string;
  quantity: string;
  unit: string;
  scenarios: Record<string, { judged?: ExpPeriod; in_place?: ExpPeriod }>;
  effect?: { days: number; mean: number; largest: number };
  monthly?: Record<string, Record<string, number | null>>;
  closer?: string;
}
export interface Experiment {
  name: string;
  title: string;
  what: string;
  judged: [string, string];
  in_place: [string, string];
  scenarios: { name: string; label: string }[];
  as_built: string;
  without: string;
  stations: ExpStation[];
  generated: string;
  runs: { scenario: string; started: string; seconds: number; model_version?: { code: string; region: string; calibration: string } }[];
}

/** The region's checks (ui/public/validation.json, tools/review_data.py). */
export interface Check {
  id: string;
  kind: string;
  quantity: string;
  data?: string;
  held_out?: string;
  period?: string;
  run?: string;
  results?: string;
  render?: string;
}
export interface DyeRun {
  run: string;
  centroid_d: number;
  spread_d: number;
  skew: number;
  peak_d: number;
  shape_rmse_per_d: number | null;
}
export interface RegionChecks {
  checks: Check[];
  dye?: { engine: string; reaches: Record<string, DyeRun[]> };
  snapshot?: { taken: string; cycle: string; station_checks: unknown };
}
