// The emulator's answer to a what-if (fdmr_runner.emulator.quick, #193), and what the editor shows of it.

export interface Quick {
  run?: string;
  days?: string[];
  changed_days?: number;
  stations?: Record<string, { model: (number | null)[]; whatif: (number | null)[] }>;
  x2?: { model: (number | null)[]; whatif: (number | null)[] };
  /** The hold-out check's word on what the emulator may answer (fdmr_runner.emulator.skill_of). */
  skill?: { scored: boolean; min_nse: number; x2_rmse_km?: number | null; stations: Record<string, { nse: number; rmse?: number }> };
  /** Stations left to the full run: under min_nse on typical days, or not scored. */
  low_skill?: { site: string; name?: string; nse: number | null }[];
  /** X2's sites among them: X2 with the what-if is then not placed. */
  x2_low_skill?: string[];
  inside_envelope?: boolean;
  outside_envelope?: { input: string; days: number }[];
  edits?: { edit: string; made: boolean; why?: string; how?: string }[];
  seconds?: number;
  error?: string;
}

export interface QuickSummary {
  /** X2 on the day it moves most: km along the estuary's axis, the model's and the what-if's. */
  x2: { day: string; model: number; whatif: number; change: string } | null;
  /** Each station on the day its EC changes most (uS/cm), the largest changes first. */
  stations: { site: string; day: string; model: number; whatif: number }[];
}

/** The stations the emulator leaves to the full run, by name, in the region's order. */
export function withheld(q: Quick): string {
  return (q.low_skill ?? []).map((r) => r.name ?? r.site).join(", ");
}

const signed = (x: number) => (x > 0 ? "+" : "") + x.toFixed(1);

export function summary(q: Quick, most = 8): QuickSummary {
  const days = q.days ?? [];
  let x2: QuickSummary["x2"] = null;
  const xm = q.x2?.model ?? [], xw = q.x2?.whatif ?? [];
  for (let i = 0; i < days.length; i++) {
    const a = xm[i], b = xw[i];
    if (a == null || b == null) continue;
    if (!x2 || Math.abs(b - a) > Math.abs(x2.whatif - x2.model)) x2 = { day: days[i], model: a, whatif: b, change: signed(b - a) };
  }
  const stations: QuickSummary["stations"] = [];
  for (const [site, s] of Object.entries(q.stations ?? {})) {
    let best: QuickSummary["stations"][number] | null = null;
    for (let i = 0; i < days.length; i++) {
      const a = s.model[i], b = s.whatif[i];
      if (a == null || b == null) continue;
      if (!best || Math.abs(b - a) > Math.abs(best.whatif - best.model)) best = { site, day: days[i], model: Math.round(a), whatif: Math.round(b) };
    }
    if (best) stations.push(best);
  }
  stations.sort((p, r) => Math.abs(r.whatif - r.model) - Math.abs(p.whatif - p.model));
  return { x2, stations: stations.slice(0, most) };
}
