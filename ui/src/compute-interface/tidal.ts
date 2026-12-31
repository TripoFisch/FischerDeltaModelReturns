import type { ReachEntry } from "./format";

/** The open-network writer samples the END of each interval. Its certainty
 * count is the number of intervals, unlike the river's inclusive sample count.
 * A day name alone would incorrectly grant the entire last UTC day. */
export interface TidalWindow {
  id: string;
  first: number;
  last: number;
  issue: number;
}

export function stamped(s?: string): number {
  if (!s || !/^\d{4}-\d\d-\d\dT\d\d:\d\d(?::\d\d)?Z$/.test(s)) return NaN;
  const ms = Date.parse(s);
  return Number.isFinite(ms) && new Date(ms).toISOString().slice(0, 16) === s.slice(0, 16) ? ms / 1000 : NaN;
}

export function tidalWindow(reach?: ReachEntry): TidalWindow | null {
  if (!reach?.network || reach.kind !== "1d-tidal-network") return null;
  const start = stamped(reach.time?.start);
  const step = reach.time?.step_s ?? NaN;
  const count = reach.certainty?.length;
  const valid = Number.isFinite(start) && Number.isSafeInteger(step) && step > 0 && count > 0;
  return { id: reach.id, issue: stamped(reach.now),
    first: valid ? start + step : NaN, last: valid ? start + count * step : NaN };
}

/** The other reach types publish on different schedules and keep their own rules.
 * A selected tidal point needs both a timestamp and all of its active day files. */
export function availableAt(window: TidalWindow | null, t: number, complete: boolean): boolean {
  return !window || (complete && t >= window.first && t <= window.last);
}
